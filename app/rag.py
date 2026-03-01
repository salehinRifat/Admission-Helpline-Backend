from pathlib import Path
import os
import json
import fitz
import numpy as np
import logging
from sentence_transformers import SentenceTransformer
import faiss

# Lower verbose logging from transformers/huggingface components
logging.getLogger('transformers').setLevel(logging.ERROR)
logging.getLogger('sentence_transformers').setLevel(logging.ERROR)
logging.getLogger('huggingface_hub').setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / 'data'
UPLOAD_DIR = DATA_DIR / 'uploads'
META_FILE = DATA_DIR / 'vector_meta.json'
INDEX_FILE = DATA_DIR / 'faiss.index'

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model

def extract_text(pdf_path: Path) -> str:
    doc = fitz.open(str(pdf_path))
    parts = []
    for page in doc:
        parts.append(page.get_text())
    return "\n".join(parts)

def chunk_text(text: str, chunk_size=400, overlap=50):
    words = text.split()
    chunks = []
    i = 0
    n = len(words)
    idx = 0
    while i < n:
        chunk_words = words[i:i+chunk_size]
        chunk = ' '.join(chunk_words)
        chunks.append({'id': idx, 'text': chunk, 'start': i, 'end': i+len(chunk_words)})
        idx += 1
        i += chunk_size - overlap
    return chunks

def _save_meta(meta):
    with open(META_FILE, 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

def _load_meta():
    if not META_FILE.exists():
        return []
    with open(META_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def build_index_from_uploads():
    files = sorted(UPLOAD_DIR.glob('*.pdf'))
    all_texts = []
    meta = []
    doc_counter = 0
    for p in files:
        text = extract_text(p)
        chunks = chunk_text(text)
        for c in chunks:
            meta.append({'doc': p.name, 'text': c['text'], 'start': c['start'], 'end': c['end']})
            all_texts.append(c['text'])
        doc_counter += 1

    if len(all_texts) == 0:
        # clear existing index if any
        if INDEX_FILE.exists():
            try:
                INDEX_FILE.unlink()
            except Exception:
                pass
        _save_meta([])
        return {'indexed': 0}

    model = get_model()
    embeddings = model.encode(all_texts, convert_to_numpy=True, show_progress_bar=False)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(np.array(embeddings, dtype='float32'))
    faiss.write_index(index, str(INDEX_FILE))
    _save_meta(meta)
    return {'indexed': len(all_texts), 'documents': doc_counter}

def add_documents_from_file(pdf_path: Path):
    text = extract_text(pdf_path)
    chunks = chunk_text(text)
    texts = [c['text'] for c in chunks]

    model = get_model()
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)

    # load or create index
    if INDEX_FILE.exists():
        index = faiss.read_index(str(INDEX_FILE))
        meta = _load_meta()
    else:
        dim = embeddings.shape[1]
        index = faiss.IndexFlatL2(dim)
        meta = []

    index.add(np.array(embeddings, dtype='float32'))
    faiss.write_index(index, str(INDEX_FILE))

    for c in chunks:
        meta.append({'doc': pdf_path.name, 'text': c['text'], 'start': c['start'], 'end': c['end']})
    _save_meta(meta)
    return {'added': len(texts)}

def query_index(query: str, top_k=4):
    if not INDEX_FILE.exists():
        return []
    model = get_model()
    q_emb = model.encode([query], convert_to_numpy=True, show_progress_bar=False)
    index = faiss.read_index(str(INDEX_FILE))
    D, I = index.search(np.array(q_emb, dtype='float32'), top_k)
    meta = _load_meta()
    results = []
    for score, idx in zip(D[0], I[0]):
        if idx < 0 or idx >= len(meta):
            continue
        m = meta[idx]
        results.append({'score': float(score), 'doc': m.get('doc'), 'text': m.get('text')})
    return results
