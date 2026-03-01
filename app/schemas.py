from pydantic import BaseModel, EmailStr
from typing import Optional, Literal
from datetime import datetime


# ── Chat ────────────────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


# ── Auth ────────────────────────────────────────────────────────────────────
class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: Literal['user', 'admin'] = 'user'


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    role: str
    name: str
    user_id: int


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


# ── Mock-test progress ───────────────────────────────────────────────────────
class StartAttempt(BaseModel):
    test_id: int


class SaveAnswer(BaseModel):
    question_id: int
    chosen: Optional[Literal['A', 'B', 'C', 'D']] = None


class AttemptOut(BaseModel):
    id: int
    test_id: int
    status: str
    score: Optional[float] = None
    started_at: datetime
    submitted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ── Quiz / Results ────────────────────────────────────────────────────────────
class QuestionOut(BaseModel):
    id: int
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    marks: int
    neg_marks: float

    class Config:
        from_attributes = True


class QuestionResult(QuestionOut):
    correct: str   # only exposed via the results endpoint


class AttemptAnswerOut(BaseModel):
    question_id: int
    chosen: Optional[str] = None
    is_correct: bool

    class Config:
        from_attributes = True


class AttemptResultOut(AttemptOut):
    questions: list[QuestionResult]
    answers: list[AttemptAnswerOut]
