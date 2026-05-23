from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # student, teacher, admin
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class KnowledgePoint(Base):
    __tablename__ = "knowledge_points"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    subject = Column(String(100), nullable=False)
    difficulty = Column(Integer, default=3)  # 1-5
    teacher_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    questions = relationship("Question", back_populates="knowledge_point")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    knowledge_point_id = Column(Integer, ForeignKey("knowledge_points.id"))
    question_text = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)  # ["A. ...", "B. ...", "C. ...", "D. ..."]
    correct_answer = Column(String(10), nullable=False)
    explanation = Column(Text)
    difficulty = Column(Integer, default=3)
    is_diagnostic = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    knowledge_point = relationship("KnowledgePoint", back_populates="questions")


class Exam(Base):
    __tablename__ = "exams"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    exam_type = Column(String(20), nullable=False)  # diagnostic, practice, final
    score = Column(Float, nullable=True)
    total_questions = Column(Integer, default=10)
    correct_count = Column(Integer, default=0)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    is_completed = Column(Boolean, default=False)


class ExamAnswer(Base):
    __tablename__ = "exam_answers"

    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))
    student_answer = Column(String(10), nullable=True)
    is_correct = Column(Boolean, nullable=True)


class WeakPoint(Base):
    __tablename__ = "weak_points"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    knowledge_point_id = Column(Integer, ForeignKey("knowledge_points.id"))
    error_count = Column(Integer, default=0)
    attempt_count = Column(Integer, default=0)
    mastery_level = Column(Float, default=0.0)  # 0.0 - 1.0
    updated_at = Column(DateTime, default=datetime.utcnow)


class AIConfig(Base):
    __tablename__ = "ai_config"

    id = Column(Integer, primary_key=True, index=True)
    provider_name = Column(String(100), nullable=False)
    api_base_url = Column(String(500), nullable=False)
    api_key = Column(String(500), nullable=False)
    selected_model = Column(String(200), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
