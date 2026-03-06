from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from pathlib import Path
import json
from .rag import UPLOAD_DIR, add_documents_from_file, build_index_from_uploads, query_index
import os
import requests
from dotenv import load_dotenv
from typing import Optional
import datetime
import logging
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from .database import engine, get_db
from . import models, schemas
from .models import User, MockTest, Question, TestAttempt, AttemptAnswer

# Prefer loading a .env from the backend folder or project root so the
# GEMINI_API_KEY set in `backend/.env` is found even when uvicorn is run
# from the repository root.
DOTENV_CANDIDATES = [
    Path(__file__).resolve().parents[1] / '.env',  # backend/.env
    Path(__file__).resolve().parents[2] / '.env',  # project root .env
    Path.cwd() / '.env',  # current working directory fallback
]
for _p in DOTENV_CANDIDATES:
    try:
        if _p.exists():
            load_dotenv(dotenv_path=str(_p))
            break
    except Exception:
        # ignore dotenv loading errors and continue to next candidate
        pass

# logger for startup/debug messages
logger = logging.getLogger("backend.app")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup_checks():
    # Create all DB tables (idempotent — skips existing)
    try:
        models.Base.metadata.create_all(bind=engine)
        logger.info("DB tables created / verified.")
    except Exception:
        logger.exception("Failed to create DB tables — check DATABASE_URL in .env")

    # Report which dotenv candidates exist and whether GEMINI key is present (without printing the key)
    existing = [str(p) for p in DOTENV_CANDIDATES if p.exists()]
    logger.info("DOTENV candidates present: %s", existing)
    has_key = bool(os.getenv('GEMINI_API_KEY'))
    logger.info("GEMINI_API_KEY present: %s", has_key)


class ChatRequest(BaseModel):
    message: str


class CareerGuidanceRequest(BaseModel):
    tag: str
    context: str
    user_input: str = ""
    constraints: str = ""


DATA_DIR = Path(__file__).resolve().parent / 'data'


def _load_json(name: str):
    path = DATA_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Data file {name} not found")
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def _call_gemini(prompt: str, prefer_only_gemini: bool = False):
    """Call Google's Generative Language API (Gemini) using API key from env.
    This attempts a simple request; if the response shape changes, code falls
    back to returning the raw JSON as text or raises an exception.
    """
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        return None

    # Prefer using the official Google Generative AI SDK if available
    try:
        from google import genai
        try:
            # Configure SDK with API key from env when available. Some SDK
            # versions accept `api_key` on Client or via genai.configure().
            model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
            try:
                # prefer passing api_key directly if supported
                client = genai.Client(api_key=api_key)
            except TypeError:
                # older/newer SDKs may not accept api_key; try configure
                try:
                    genai.configure(api_key=api_key)
                except Exception:
                    pass
                client = genai.Client()
            resp = client.models.generate_content(model=model, contents=prompt)
            # SDK typically exposes a `text` property
            if hasattr(resp, 'text') and resp.text:
                return resp.text
            # Some SDK responses expose `output` or other attributes
            if hasattr(resp, 'output') and resp.output:
                return resp.output
            # Try to convert to dict / string as last resort
            try:
                obj = resp if isinstance(resp, dict) else getattr(resp, '__dict__', None)
                if isinstance(obj, dict):
                    return obj.get('text') or obj.get('output') or json.dumps(obj)
            except Exception:
                pass
        except Exception:
            logger.exception('GenAI SDK call failed; falling back to REST')
    except Exception:
        # SDK not available; will fall back to REST
        logger.debug('google.genai SDK not available; using REST fallback')

    # Use the public REST endpoint; pass API key as query param.
    # Some Google accounts / API versions may require a different base path (v1 vs v1beta2).
    urls_to_try = [
        'https://generativelanguage.googleapis.com/v1beta2/models/text-bison-001:generate',
        'https://generativelanguage.googleapis.com/v1/models/text-bison-001:generate'
    ]
    payload = {
        "prompt": {"text": prompt},
        "maxOutputTokens": 512
    }
    data = None
    last_resp_text = None
    try:
        for url in urls_to_try:
            try:
                resp = requests.post(url, params={'key': api_key}, json=payload, timeout=10)
            except Exception as e:
                logger.exception("HTTP request to Gemini endpoint failed: %s", url)
                continue
            last_resp_text = resp.text[:2000] if resp.text else None
            if resp.status_code == 404:
                logger.warning("Gemini endpoint returned 404 for URL %s - response: %s", url, last_resp_text)
                # try next candidate URL
                continue
            try:
                resp.raise_for_status()
            except Exception:
                # log full response for diagnostics
                logger.error("Gemini REST error (status=%s) for URL %s: %s", resp.status_code, url, last_resp_text)
                continue
            try:
                data = resp.json()
            except Exception:
                logger.exception("Failed to decode JSON from Gemini response")
                data = None
            # if we reach here, we have a successful response
            break
        # Try common fields used by various GenAI responses
        reply = None
        if isinstance(data, dict):
            if 'candidates' in data and len(data['candidates'])>0:
                cand = data['candidates'][0]
                reply = cand.get('output') or cand.get('content') or cand.get('text')
            if not reply:
                # other possible shapes
                reply = data.get('output') or data.get('result') or None
        if not reply:
            # As a last resort, stringify the returned JSON
            reply = json.dumps(data)
        # If Gemini produced a reply, return it immediately
        if reply:
            return reply
        # If caller requested Gemini-only behavior, stop here and do not
        # attempt OpenAI or local mock fallbacks.
        if prefer_only_gemini:
            logger.info('prefer_only_gemini enabled: not falling back to other LLMs')
            return None
    except Exception:
        # log failure for debugging (do not include API key)
        logger.exception("Gemini REST request failed (outer exception)")
        return None
    if data is None:
        logger.error("Gemini REST requests exhausted. Last response snippet: %s", last_resp_text)
    else:
        # proceed to extract reply from data
        reply = None
        if isinstance(data, dict):
            if 'candidates' in data and len(data['candidates'])>0:
                cand = data['candidates'][0]
                reply = cand.get('output') or cand.get('content') or cand.get('text')
            if not reply:
                reply = data.get('output') or data.get('result') or None
        if reply:
            return reply

    # If Gemini (SDK + REST) didn't produce a result, try OpenAI as a fallback
    openai_key = os.getenv('OPENAI_API_KEY')
    if openai_key:
        try:
            headers = {
                'Authorization': f'Bearer {openai_key}',
                'Content-Type': 'application/json'
            }
            o_payload = {
                'model': os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo'),
                'messages': [
                    {'role': 'system', 'content': MASTER_SYSTEM_PROMPT},
                    {'role': 'user', 'content': prompt}
                ],
                'max_tokens': 512,
                'temperature': 0.2,
            }
            o_resp = requests.post('https://api.openai.com/v1/chat/completions', headers=headers, json=o_payload, timeout=15)
            try:
                o_resp.raise_for_status()
                o_data = o_resp.json()
                if isinstance(o_data, dict) and 'choices' in o_data and len(o_data['choices'])>0:
                    text = o_data['choices'][0].get('message', {}).get('content')
                    if text:
                        return text
            except Exception:
                logger.exception('OpenAI fallback request failed: %s', o_resp.text[:1000] if o_resp is not None else 'no response')
        except Exception:
            logger.exception('OpenAI fallback exception')

    # As a last resort return a local mock so frontend still receives a helpful message.
    logger.warning('Falling back to local mock response for prompt')
    return (
        "This is a development fallback reply. The real LLM call failed or no API key is configured. "
        "Set GEMINI_API_KEY or OPENAI_API_KEY to enable real responses."
    )



@app.get('/api/debug/gemini')
def debug_gemini():
    """Safe debug endpoint: reports whether GEMINI_API_KEY appears set and the configured model.
    This does NOT return the API key itself.
    """
    return {
        'has_key': bool(os.getenv('GEMINI_API_KEY')),
        'model': os.getenv('GEMINI_MODEL') or 'not-set'
    }


@app.get('/api/health')
def health():
    return {"status": "ok"}


MASTER_SYSTEM_PROMPT = (
    "You are a career guidance assistant for university and college students.\n"
    "You give practical, personalized, and actionable advice.\n"
    "You ask clarifying questions when needed.\n"
    "You provide step-by-step guidance, examples, and resources.\n"
    "Your tone is friendly, clear, and student-focused.\n"
    "Avoid generic answers. Tailor advice based on the user's background.\n"
)


@app.post('/api/career-guidance')
def career_guidance(req: CareerGuidanceRequest):
    tag = (req.tag or '').strip()
    context = (req.context or '').strip()
    user_in = (req.user_input or '').strip()
    constraints = (req.constraints or '').strip()

    # Card-specific instruction templates
    templates = {
        'Choosing a Major': (
            "The user is seeking help choosing an academic major.\n"
            "Do NOT ask questions.\n"
            "Directly suggest 2–3 suitable majors in Bold Title.\n"
            "For each major, explain why it is important, career opportunities, and skills to start building now.\n"
        ),

        'Scholarships': (
            "The user wants scholarship guidance.\n"
            "Do NOT ask questions.\n"
            "Suggest 2–3 suitable scholarship types based on common student profiles.\n"
            "Explain why each scholarship type is important, who it is best for, application strategy, and skills/documents to prepare.\n"
        ),

        'Unit Exams': (
            "The user is preparing for university admission or unit exams.\n"
            "Do NOT ask questions.\n"
            "Provide a structured preparation strategy.\n"
            "Include study plan structure, subject-wise approach, mock test strategy, and revision techniques.\n"
        ),

        'Career Paths': (
            "The user wants career guidance after graduation.\n"
            "Do NOT ask questions.\n"
            "Suggest 2–3 possible career paths.\n"
            "For each path, explain why it is valuable, entry-level roles, required skills, and certifications or internships to pursue.\n"
        ),

        'Tags': (
            "The user clicked a specific tag.\n"
            "Do NOT ask questions.\n"
            "Provide focused, structured guidance related only to that topic.\n"
            "Include explanation, opportunities, and skills/resources to start with.\n"
        )
    }

    # Determine which template to use
    chosen = templates.get(tag) or ''

    # Build prompt
    prompt_parts = [MASTER_SYSTEM_PROMPT]
    prompt_parts.append(f"SECTION: {tag}\n")
    if context:
        prompt_parts.append(f"CONTEXT:\n{context}\n")
    if user_in:
        prompt_parts.append(f"USER_BACKGROUND:\n{user_in}\n")
    if constraints:
        prompt_parts.append(f"CONSTRAINTS:\n{constraints}\n")
    if chosen:
        prompt_parts.append("INSTRUCTIONS:\n" + chosen)

    prompt_parts.append("Response should be clear, step-by-step, and use markdown formatting (headings, bold, lists) so it can be displayed cleanly in the frontend.")

    full_prompt = "\n".join(prompt_parts)

    # Call generative model (prefer Gemini only for career guidance)
    reply = _call_gemini(full_prompt, prefer_only_gemini=True)
    if reply:
        return {"answer": reply, "is_stub": False}

    # Fallback
    return {"answer": "Service unavailable. Please try again later.", "is_stub": True}


@app.post('/api/chat')
def chat(req: ChatRequest):
    user_msg = req.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="Empty message")
    # Retrieval-augmented step: search vector store for related chunks
    try:
        retrieved = query_index(user_msg, top_k=4)
    except Exception:
        retrieved = []

    # Build prompt with strict system instruction to only answer admission-related questions
    system_instruct = (
        "You are an assistant that ONLY answers admission-related questions using the provided admission circulars and resources. "
        "If the user's question is outside admissions, politely decline and suggest they ask admission-related questions. "
        "Use the CONTEXT sections below to answer and cite sources when applicable."
    )

    context_parts = []
    for i, r in enumerate(retrieved):
        context_parts.append(f"[CONTEXT {i+1} | source={r.get('doc')} ]\n{r.get('text')}\n")

    prompt = system_instruct + "\n\n" + "\n\n".join(context_parts) + "\n\nUser: " + user_msg

    gemini_reply = _call_gemini(prompt)

    # Prepare structured sources from retrieved chunks
    sources = []
    for r in retrieved:
        sources.append({
            'doc': r.get('doc'),
            'score': r.get('score'),
            'excerpt': (r.get('text') or '')[:400]
        })

    if gemini_reply:
        return {
            "answer": gemini_reply,
            "sources": sources,
            "retrieved": retrieved,
            "is_stub": False
        }

    # Fallback stub response when no API key or external call failed
    reply = f"You asked: {user_msg}. (This is a stub response; integrate chatbot here.)"
    return {
        "answer": reply,
        "sources": sources,
        "retrieved": retrieved,
        "is_stub": True
    }


@app.get('/api/career')
def get_career():
    return _load_json('career.json')


@app.get('/api/deadlines')
def get_deadlines(upcoming: bool = True, days_ahead: Optional[int] = None, limit: int = 100, sort: str = 'asc', university: Optional[str] = None, unit_code: Optional[str] = None):
    """Return a structured list of admission deadlines.

    Query parameters:
    - `upcoming` (bool): if true, exclude past deadlines (default: true)
    - `days_ahead` (int|None): if set, only include deadlines within this many days
    - `limit` (int): max number of items to return (default: 100)
    - `sort` (str): 'asc' or 'desc' by due date (default: 'asc')
    """
    data = _load_json('deadlines.json')
    items = []
    if isinstance(data, dict):
        items = data.get('deadlines', [])
    elif isinstance(data, list):
        items = data

    processed = []
    today = datetime.date.today()
    for entry in items:
        # normalize fields
        eid = entry.get('id')
        unit = entry.get('unit') or entry.get('name') or entry.get('title')
        raw_due = entry.get('due')
        try:
            due_date = datetime.date.fromisoformat(raw_due)
        except Exception:
            # skip entries with invalid date formats
            continue

        days_until = (due_date - today).days
        status = 'past' if days_until < 0 else ('due_today' if days_until == 0 else 'upcoming')

        processed.append({
            'id': eid,
            'unit': unit,
            'due': due_date.isoformat(),
            'days_until': days_until,
            'status': status,
            'raw': entry,
        })

    # filters
    if upcoming:
        processed = [p for p in processed if p['status'] != 'past']
    if days_ahead is not None:
        processed = [p for p in processed if 0 <= p['days_until'] <= int(days_ahead)]
    if university:
        processed = [p for p in processed if p.get('university') and p.get('university').lower() == university.lower()]
    if unit_code:
        processed = [p for p in processed if p.get('unit_code') and p.get('unit_code').lower() == unit_code.lower()]

    # sort
    reverse = sort.lower() == 'desc'
    processed.sort(key=lambda x: x['due'], reverse=reverse)

    limited = processed[: max(0, int(limit))]
    return {
        'count': len(limited),
        'total': len(processed),
        'deadlines': limited,
    }


@app.get('/api/cutmarks')
def get_cutmarks():
    return _load_json('cutmarks.json')


@app.get('/api/mocktests')
def get_mocktests():
    return _load_json('mocktests.json')


@app.get('/api/contact')
def get_contact():
    return _load_json('contact.json')


@app.post('/api/admin/upload-circular')
async def upload_circular(file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail='Only PDF files are accepted')
    dest = UPLOAD_DIR / file.filename
    with open(dest, 'wb') as f:
        content = await file.read()
        f.write(content)

    res = add_documents_from_file(dest)
    return {"status": "ok", "file": file.filename, "added": res.get('added', 0)}


@app.post('/api/admin/reindex')
def reindex():
    res = build_index_from_uploads()
    return {"status":"ok", **res}


@app.get('/api/search')
def search(q: str, k: int = 4):
    results = query_index(q, top_k=k)
    return {"query": q, "results": results}


@app.get('/api/admin/docs')
def list_docs():
    # list uploaded pdfs and indexed counts from meta
    files = []
    try:
        for p in sorted(UPLOAD_DIR.glob('*.pdf')):
            files.append(p.name)
    except Exception:
        files = []

    # load meta to compute indexed chunk counts per doc
    try:
        meta = []
        meta_path = DATA_DIR / 'vector_meta.json'
        if meta_path.exists():
            with open(meta_path, 'r', encoding='utf-8') as f:
                meta = json.load(f)
        counts = {}
        for m in meta:
            d = m.get('doc')
            counts[d] = counts.get(d, 0) + 1
    except Exception:
        counts = {}

    return {"files": files, "indexed_counts": counts}


@app.delete('/api/admin/delete')
def delete_doc(filename: str):
    # delete uploaded PDF and reindex
    try:
        target = UPLOAD_DIR / filename
        if target.exists():
            target.unlink()
        else:
            raise HTTPException(status_code=404, detail='File not found')
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # rebuild index from remaining uploads
    try:
        res = build_index_from_uploads()
    except Exception as e:
        return {"status": "deleted", "reindex": "failed", "error": str(e)}

    return {"status": "deleted", "reindex": res}


# ── Auth helpers ─────────────────────────────────────────────────────────────
_pwd_ctx = CryptContext(schemes=['bcrypt'], deprecated='auto')
_oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/auth/login')
import bcrypt as _bcrypt_lib

SECRET_KEY = os.getenv('SECRET_KEY', 'change-me')
ALGORITHM  = 'HS256'
TOKEN_EXP   = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', 1440))


def _hash(pw: str) -> str:
    pw_bytes = pw.encode('utf-8')[:72]
    return _bcrypt_lib.hashpw(pw_bytes, _bcrypt_lib.gensalt()).decode('utf-8')


def _verify(plain: str, hashed: str) -> bool:
    try:
        plain_bytes = plain.encode('utf-8')[:72]
        hashed_bytes = hashed.encode('utf-8') if isinstance(hashed, str) else hashed
        return _bcrypt_lib.checkpw(plain_bytes, hashed_bytes)
    except Exception:
        return False


def _create_token(data: dict) -> str:
    payload = data.copy()
    # jose requires 'sub' to be a string
    if 'sub' in payload:
        payload['sub'] = str(payload['sub'])
    payload['exp'] = datetime.datetime.utcnow() + datetime.timedelta(minutes=TOKEN_EXP)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def _get_current_user(token: str = Depends(_oauth2_scheme), db: Session = Depends(get_db)) -> User:
    creds_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Invalid or expired token',
        headers={'WWW-Authenticate': 'Bearer'},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        sub = payload.get('sub')
        if sub is None:
            raise creds_exc
        user_id: int = int(sub)
    except JWTError:
        raise creds_exc
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise creds_exc
    return user


def _require_admin(current: User = Depends(_get_current_user)) -> User:
    if current.role != 'admin':
        raise HTTPException(status_code=403, detail='Admin access required')
    return current


# ── Auth routes ──────────────────────────────────────────────────────────────
@app.post('/api/auth/register', response_model=schemas.Token, status_code=201)
def register(body: schemas.UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=409, detail='Email already registered')
    user = User(
        name=body.name,
        email=body.email,
        hashed_password=_hash(body.password),
        role=body.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = _create_token({'sub': user.id, 'role': user.role})
    return schemas.Token(access_token=token, role=user.role, name=user.name, user_id=user.id)


@app.post('/api/auth/login', response_model=schemas.Token)
def login(body: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not _verify(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail='Invalid email or password')
    token = _create_token({'sub': user.id, 'role': user.role})
    return schemas.Token(access_token=token, role=user.role, name=user.name, user_id=user.id)


@app.get('/api/auth/me', response_model=schemas.UserOut)
def me(current: User = Depends(_get_current_user)):
    return current


# ── Mock-test progress routes ────────────────────────────────────────────────
@app.post('/api/attempts', response_model=schemas.AttemptOut, status_code=201)
def start_attempt(body: schemas.StartAttempt, db: Session = Depends(get_db),
                  current: User = Depends(_get_current_user)):
    # Prevent duplicate in-progress attempts for same user+test
    existing = db.query(TestAttempt).filter(
        TestAttempt.user_id == current.id,
        TestAttempt.test_id == body.test_id,
        TestAttempt.status  == 'in_progress',
    ).first()
    if existing:
        return existing
    attempt = TestAttempt(user_id=current.id, test_id=body.test_id)
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return attempt


@app.put('/api/attempts/{attempt_id}/answer')
def save_answer(attempt_id: int, body: schemas.SaveAnswer,
               db: Session = Depends(get_db),
               current: User = Depends(_get_current_user)):
    attempt = db.query(TestAttempt).filter(
        TestAttempt.id == attempt_id,
        TestAttempt.user_id == current.id,
    ).first()
    if not attempt:
        raise HTTPException(status_code=404, detail='Attempt not found')
    if attempt.status == 'submitted':
        raise HTTPException(status_code=400, detail='Attempt already submitted')

    q = db.query(Question).filter(Question.id == body.question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail='Question not found')

    ans = db.query(AttemptAnswer).filter(
        AttemptAnswer.attempt_id  == attempt_id,
        AttemptAnswer.question_id == body.question_id,
    ).first()
    is_correct = body.chosen is not None and body.chosen == q.correct
    if ans:
        ans.chosen     = body.chosen
        ans.is_correct = is_correct
    else:
        ans = AttemptAnswer(
            attempt_id=attempt_id,
            question_id=body.question_id,
            chosen=body.chosen,
            is_correct=is_correct,
        )
        db.add(ans)
    db.commit()
    return {'status': 'saved'}


@app.post('/api/attempts/{attempt_id}/submit', response_model=schemas.AttemptOut)
def submit_attempt(attempt_id: int, db: Session = Depends(get_db),
                   current: User = Depends(_get_current_user)):
    attempt = db.query(TestAttempt).filter(
        TestAttempt.id == attempt_id,
        TestAttempt.user_id == current.id,
    ).first()
    if not attempt:
        raise HTTPException(status_code=404, detail='Attempt not found')
    if attempt.status == 'submitted':
        return attempt

    # Calculate score: +marks for correct, -neg_marks for wrong, 0 for skipped
    answers = db.query(AttemptAnswer).filter(AttemptAnswer.attempt_id == attempt_id).all()
    score = 0.0
    for a in answers:
        q = db.query(Question).filter(Question.id == a.question_id).first()
        if a.chosen is None:
            continue
        if a.is_correct:
            score += float(q.marks)
        else:
            score -= float(q.neg_marks)

    attempt.score        = round(score, 2)
    attempt.status       = 'submitted'
    attempt.submitted_at = datetime.datetime.utcnow()
    db.commit()
    db.refresh(attempt)
    return attempt


@app.get('/api/attempts', response_model=list[schemas.AttemptOut])
def get_my_attempts(db: Session = Depends(get_db),
                    current: User = Depends(_get_current_user)):
    return db.query(TestAttempt).filter(TestAttempt.user_id == current.id)\
             .order_by(TestAttempt.started_at.desc()).all()


# Return questions for a test (no correct answer exposed)
@app.get('/api/tests/{test_id}/questions', response_model=list[schemas.QuestionOut])
def get_questions(test_id: int, db: Session = Depends(get_db),
                  _: User = Depends(_get_current_user)):
    test = db.query(MockTest).filter(MockTest.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail='Test not found')
    return db.query(Question).filter(Question.test_id == test_id).order_by(Question.id).all()


# Return full results with correct answers after submission
@app.get('/api/attempts/{attempt_id}/results', response_model=schemas.AttemptResultOut)
def get_attempt_results(attempt_id: int, db: Session = Depends(get_db),
                        current: User = Depends(_get_current_user)):
    attempt = db.query(TestAttempt).filter(
        TestAttempt.id == attempt_id,
        TestAttempt.user_id == current.id,
    ).first()
    if not attempt:
        raise HTTPException(status_code=404, detail='Attempt not found')
    if attempt.status != 'submitted':
        raise HTTPException(status_code=400, detail='Test not yet submitted')

    questions = db.query(Question).filter(Question.test_id == attempt.test_id)\
                  .order_by(Question.id).all()
    answers   = db.query(AttemptAnswer).filter(AttemptAnswer.attempt_id == attempt_id).all()

    return {
        'id':           attempt.id,
        'test_id':      attempt.test_id,
        'status':       attempt.status,
        'score':        float(attempt.score) if attempt.score is not None else 0.0,
        'started_at':   attempt.started_at,
        'submitted_at': attempt.submitted_at,
        'questions':    questions,
        'answers':      answers,
    }


# Admin: list all users
@app.get('/api/admin/users', response_model=list[schemas.UserOut])
def list_users(db: Session = Depends(get_db), _: User = Depends(_require_admin)):
    return db.query(User).order_by(User.id).all()


# ── Admin: Mock-test CRUD ──────────────────────────────────────────────────────

def _sync_mocktests_json(db: Session):
    """Keep mocktests.json in sync with the database so GET /api/mocktests stays accurate."""
    tests = db.query(MockTest).order_by(MockTest.id).all()
    data = []
    for t in tests:
        q_count = db.query(Question).filter(Question.test_id == t.id).count()
        data.append({
            'id': t.id,
            'title': t.title,
            'unit': t.unit,
            'year': t.year,
            'duration_mins': t.duration_mins,
            'total_marks': t.total_marks,
            'total_questions': q_count,
        })
    path = DATA_DIR / 'mocktests.json'
    with open(path, 'w', encoding='utf-8') as f:
        json.dump({'mocktests': data}, f, ensure_ascii=False, indent=2)


@app.post('/api/admin/mocktests', status_code=201)
def create_mocktest(body: schemas.MockTestCreate, db: Session = Depends(get_db),
                    _: User = Depends(_require_admin)):
    test = MockTest(
        title=body.title,
        unit=body.unit,
        year=body.year,
        duration_mins=body.duration_mins,
        total_marks=body.total_marks,
    )
    db.add(test)
    db.commit()
    db.refresh(test)
    _sync_mocktests_json(db)
    return {'id': test.id, 'title': test.title, 'unit': test.unit,
            'year': test.year, 'duration_mins': test.duration_mins,
            'total_marks': test.total_marks, 'question_count': 0}


@app.delete('/api/admin/mocktests/{test_id}')
def delete_mocktest(test_id: int, db: Session = Depends(get_db),
                    _: User = Depends(_require_admin)):
    test = db.query(MockTest).filter(MockTest.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail='Test not found')
    db.delete(test)
    db.commit()
    _sync_mocktests_json(db)
    return {'status': 'deleted', 'id': test_id}


@app.get('/api/admin/mocktests/{test_id}/questions', response_model=list[schemas.QuestionAdminOut])
def admin_list_questions(test_id: int, db: Session = Depends(get_db),
                         _: User = Depends(_require_admin)):
    test = db.query(MockTest).filter(MockTest.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail='Test not found')
    return db.query(Question).filter(Question.test_id == test_id).order_by(Question.id).all()


@app.post('/api/admin/mocktests/{test_id}/questions', status_code=201)
def add_question_to_test(test_id: int, body: schemas.QuestionCreate,
                         db: Session = Depends(get_db),
                         _: User = Depends(_require_admin)):
    test = db.query(MockTest).filter(MockTest.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail='Test not found')
    q = Question(
        test_id=test_id,
        question=body.question,
        option_a=body.option_a,
        option_b=body.option_b,
        option_c=body.option_c,
        option_d=body.option_d,
        correct=body.correct,
        marks=body.marks,
        neg_marks=body.neg_marks,
    )
    db.add(q)
    db.commit()
    db.refresh(q)
    _sync_mocktests_json(db)
    return {'id': q.id, 'status': 'added'}


@app.delete('/api/admin/questions/{question_id}')
def delete_question(question_id: int, db: Session = Depends(get_db),
                    _: User = Depends(_require_admin)):
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail='Question not found')
    test_id = q.test_id
    db.delete(q)
    db.commit()
    _sync_mocktests_json(db)
    return {'status': 'deleted', 'id': question_id, 'test_id': test_id}


@app.put('/api/admin/mocktests/{test_id}')
def update_mocktest(test_id: int, body: schemas.MockTestUpdate,
                    db: Session = Depends(get_db),
                    _: User = Depends(_require_admin)):
    test = db.query(MockTest).filter(MockTest.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail='Test not found')
    if body.title       is not None: test.title        = body.title
    if body.unit        is not None: test.unit         = body.unit
    if body.year        is not None: test.year         = body.year
    if body.duration_mins is not None: test.duration_mins = body.duration_mins
    if body.total_marks is not None: test.total_marks  = body.total_marks
    db.commit()
    db.refresh(test)
    _sync_mocktests_json(db)
    q_count = db.query(Question).filter(Question.test_id == test_id).count()
    return {'id': test.id, 'title': test.title, 'unit': test.unit,
            'year': test.year, 'duration_mins': test.duration_mins,
            'total_marks': test.total_marks, 'total_questions': q_count}


@app.get('/api/admin/all-attempts')
def admin_all_attempts(db: Session = Depends(get_db),
                       _: User = Depends(_require_admin)):
    attempts = db.query(TestAttempt).order_by(TestAttempt.started_at.desc()).all()
    result = []
    for a in attempts:
        user = db.query(User).filter(User.id == a.user_id).first()
        test = db.query(MockTest).filter(MockTest.id == a.test_id).first()
        result.append({
            'id':           a.id,
            'user_id':      a.user_id,
            'user_name':    user.name  if user else 'Unknown',
            'user_email':   user.email if user else '—',
            'test_id':      a.test_id,
            'test_title':   test.title if test else f'Test #{a.test_id}',
            'test_unit':    test.unit  if test else '?',
            'status':       a.status,
            'score':        float(a.score) if a.score is not None else None,
            'started_at':   a.started_at,
            'submitted_at': a.submitted_at,
        })
    return result


@app.get('/api/admin/attempts/{attempt_id}/results')
def admin_attempt_results(attempt_id: int, db: Session = Depends(get_db),
                          _: User = Depends(_require_admin)):
    attempt = db.query(TestAttempt).filter(TestAttempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail='Attempt not found')
    if attempt.status != 'submitted':
        raise HTTPException(status_code=400, detail='Test not yet submitted')
    user      = db.query(User).filter(User.id == attempt.user_id).first()
    test      = db.query(MockTest).filter(MockTest.id == attempt.test_id).first()
    questions = db.query(Question).filter(Question.test_id == attempt.test_id)\
                  .order_by(Question.id).all()
    answers   = db.query(AttemptAnswer).filter(AttemptAnswer.attempt_id == attempt_id).all()
    return {
        'id':           attempt.id,
        'user_name':    user.name  if user else 'Unknown',
        'user_email':   user.email if user else '—',
        'test_title':   test.title if test else f'Test #{attempt.test_id}',
        'test_unit':    test.unit  if test else '?',
        'status':       attempt.status,
        'score':        float(attempt.score) if attempt.score is not None else 0.0,
        'started_at':   attempt.started_at,
        'submitted_at': attempt.submitted_at,
        'questions':    [{
            'id': q.id, 'question': q.question,
            'option_a': q.option_a, 'option_b': q.option_b,
            'option_c': q.option_c, 'option_d': q.option_d,
            'correct': q.correct, 'marks': q.marks, 'neg_marks': float(q.neg_marks)
        } for q in questions],
        'answers': [{
            'question_id': a.question_id,
            'chosen': a.chosen,
            'is_correct': a.is_correct
        } for a in answers],
    }


@app.delete('/api/admin/attempts/{attempt_id}')
def admin_delete_attempt(attempt_id: int, db: Session = Depends(get_db),
                          _: User = Depends(_require_admin)):
    attempt = db.query(TestAttempt).filter(TestAttempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail='Attempt not found')
    db.delete(attempt)
    db.commit()
    return {'status': 'deleted', 'id': attempt_id}
