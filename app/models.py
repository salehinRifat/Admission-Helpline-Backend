from sqlalchemy import (
    Column, Integer, String, Boolean, Enum, Text,
    DECIMAL, TIMESTAMP, ForeignKey, SmallInteger
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
import enum


class RoleEnum(str, enum.Enum):
    user  = 'user'
    admin = 'admin'


class User(Base):
    __tablename__ = 'users'
    id             = Column(Integer, primary_key=True, index=True)
    name           = Column(String(100), nullable=False)
    email          = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(256), nullable=False)
    role           = Column(Enum('user', 'admin'), nullable=False, default='user')
    created_at     = Column(TIMESTAMP, server_default=func.now())

    attempts = relationship('TestAttempt', back_populates='user', cascade='all, delete-orphan')


class MockTest(Base):
    __tablename__ = 'mock_tests'
    id            = Column(Integer, primary_key=True, index=True)
    title         = Column(String(200), nullable=False)
    unit          = Column(String(10),  nullable=False)
    year          = Column(SmallInteger, nullable=False)
    duration_mins = Column(Integer, nullable=False, default=60)
    total_marks   = Column(Integer, nullable=False, default=100)
    created_at    = Column(TIMESTAMP, server_default=func.now())

    questions = relationship('Question', back_populates='test', cascade='all, delete-orphan')
    attempts  = relationship('TestAttempt', back_populates='test', cascade='all, delete-orphan')


class Question(Base):
    __tablename__ = 'questions'
    id         = Column(Integer, primary_key=True, index=True)
    test_id    = Column(Integer, ForeignKey('mock_tests.id', ondelete='CASCADE'), nullable=False)
    question   = Column(Text, nullable=False)
    option_a   = Column(String(500), nullable=False)
    option_b   = Column(String(500), nullable=False)
    option_c   = Column(String(500), nullable=False)
    option_d   = Column(String(500), nullable=False)
    correct    = Column(Enum('A', 'B', 'C', 'D'), nullable=False)
    marks      = Column(Integer, nullable=False, default=1)
    neg_marks  = Column(DECIMAL(4, 2), nullable=False, default=0.25)

    test    = relationship('MockTest', back_populates='questions')
    answers = relationship('AttemptAnswer', back_populates='question', cascade='all, delete-orphan')


class AttemptStatus(str, enum.Enum):
    in_progress = 'in_progress'
    submitted   = 'submitted'


class TestAttempt(Base):
    __tablename__ = 'test_attempts'
    id           = Column(Integer, primary_key=True, index=True)
    user_id      = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    test_id      = Column(Integer, ForeignKey('mock_tests.id', ondelete='CASCADE'), nullable=False)
    started_at   = Column(TIMESTAMP, server_default=func.now())
    submitted_at = Column(TIMESTAMP, nullable=True)
    score        = Column(DECIMAL(6, 2), nullable=True)
    status       = Column(Enum('in_progress', 'submitted'), nullable=False, default='in_progress')

    user    = relationship('User', back_populates='attempts')
    test    = relationship('MockTest', back_populates='attempts')
    answers = relationship('AttemptAnswer', back_populates='attempt', cascade='all, delete-orphan')


class AttemptAnswer(Base):
    __tablename__ = 'attempt_answers'
    id          = Column(Integer, primary_key=True, index=True)
    attempt_id  = Column(Integer, ForeignKey('test_attempts.id', ondelete='CASCADE'), nullable=False)
    question_id = Column(Integer, ForeignKey('questions.id', ondelete='CASCADE'), nullable=False)
    chosen      = Column(Enum('A', 'B', 'C', 'D'), nullable=True)   # NULL = skipped
    is_correct  = Column(Boolean, nullable=False, default=False)

    attempt  = relationship('TestAttempt', back_populates='answers')
    question = relationship('Question', back_populates='answers')
