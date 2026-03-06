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


# ── Admin: Mock-test management ───────────────────────────────────────────────
class MockTestCreate(BaseModel):
    title: str
    unit: Literal['A', 'B', 'C', 'D']
    year: int
    duration_mins: int = 60
    total_marks: int = 100


class MockTestUpdate(BaseModel):
    title: Optional[str] = None
    unit: Optional[Literal['A', 'B', 'C', 'D']] = None
    year: Optional[int] = None
    duration_mins: Optional[int] = None
    total_marks: Optional[int] = None


class MockTestOut(BaseModel):
    id: int
    title: str
    unit: str
    year: int
    duration_mins: int
    total_marks: int
    question_count: int = 0

    class Config:
        from_attributes = True


class QuestionCreate(BaseModel):
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct: Literal['A', 'B', 'C', 'D']
    marks: int = 1
    neg_marks: float = 0.25


class QuestionAdminOut(BaseModel):
    id: int
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct: str
    marks: int
    neg_marks: float

    class Config:
        from_attributes = True


# ── Admin: User attempt overview ──────────────────────────────────────────────
class AttemptAdminOut(BaseModel):
    id: int
    user_id: int
    user_name: str
    user_email: str
    test_id: int
    test_title: str
    test_unit: str
    status: str
    score: Optional[float] = None
    started_at: datetime
    submitted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
