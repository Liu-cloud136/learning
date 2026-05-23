from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

from database import get_db, init_db
from models import User, KnowledgePoint, Question, Exam, ExamAnswer, WeakPoint, AIConfig
from auth import hash_password, verify_password, create_access_token, decode_token
from ai_service import fetch_model_list, generate_questions_from_ai

app = FastAPI(title="Personalized Learning System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()


@app.on_event("startup")
async def startup():
    await init_db()
    async for db in get_db():
        existing = await db.execute(select(User).where(User.username == "admin"))
        if not existing.scalar_one_or_none():
            admin = User(
                username="admin",
                password_hash=hash_password("admin123"),
                role="admin",
                name="Administrator"
            )
            teacher = User(
                username="teacher",
                password_hash=hash_password("teacher123"),
                role="teacher",
                name="Default Teacher"
            )
            student = User(
                username="student",
                password_hash=hash_password("student123"),
                role="student",
                name="Default Student"
            )
            db.add_all([admin, teacher, student])
            await db.commit()
        break


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    try:
        payload = decode_token(credentials.credentials)
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# ===== Auth Routes =====

class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    name: str
    role: str = "student"


@app.post("/api/auth/login")
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == req.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return {
        "token": token,
        "user": {"id": user.id, "username": user.username, "name": user.name, "role": user.role}
    }


@app.post("/api/auth/register")
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.username == req.username))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username already exists")

    user = User(
        username=req.username,
        password_hash=hash_password(req.password),
        role=req.role,
        name=req.name
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return {
        "token": token,
        "user": {"id": user.id, "username": user.username, "name": user.name, "role": user.role}
    }


@app.get("/api/auth/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {"id": current_user.id, "username": current_user.username, "name": current_user.name, "role": current_user.role}


# ===== Knowledge Point Routes =====

class KnowledgePointCreate(BaseModel):
    title: str
    content: str
    subject: str
    difficulty: int = 3


@app.get("/api/knowledge-points")
async def list_knowledge_points(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(KnowledgePoint).order_by(KnowledgePoint.created_at.desc()))
    points = result.scalars().all()
    return [
        {"id": p.id, "title": p.title, "content": p.content, "subject": p.subject,
         "difficulty": p.difficulty, "teacher_id": p.teacher_id, "created_at": str(p.created_at)}
        for p in points
    ]


@app.post("/api/knowledge-points")
async def create_knowledge_point(
    req: KnowledgePointCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ("teacher", "admin"):
        raise HTTPException(status_code=403, detail="Only teachers can create knowledge points")

    kp = KnowledgePoint(
        title=req.title,
        content=req.content,
        subject=req.subject,
        difficulty=req.difficulty,
        teacher_id=current_user.id
    )
    db.add(kp)
    await db.commit()
    await db.refresh(kp)
    return {"id": kp.id, "title": kp.title, "content": kp.content, "subject": kp.subject, "difficulty": kp.difficulty}


@app.delete("/api/knowledge-points/{kp_id}")
async def delete_knowledge_point(
    kp_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ("teacher", "admin"):
        raise HTTPException(status_code=403, detail="Only teachers can delete knowledge points")

    result = await db.execute(select(KnowledgePoint).where(KnowledgePoint.id == kp_id))
    kp = result.scalar_one_or_none()
    if not kp:
        raise HTTPException(status_code=404, detail="Knowledge point not found")

    await db.delete(kp)
    await db.commit()
    return {"message": "Deleted successfully"}


# ===== AI Config Routes =====

class AIConfigCreate(BaseModel):
    provider_name: str
    api_base_url: str
    api_key: str
    selected_model: Optional[str] = None


@app.get("/api/ai-config")
async def get_ai_config(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    result = await db.execute(select(AIConfig).where(AIConfig.is_active == True))
    config = result.scalar_one_or_none()
    if not config:
        return None
    return {
        "id": config.id,
        "provider_name": config.provider_name,
        "api_base_url": config.api_base_url,
        "api_key": config.api_key[:8] + "..." if config.api_key else "",
        "api_key_full": config.api_key,
        "selected_model": config.selected_model,
    }


@app.post("/api/ai-config")
async def save_ai_config(
    req: AIConfigCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    result = await db.execute(select(AIConfig).where(AIConfig.is_active == True))
    existing = result.scalar_one_or_none()

    if existing:
        existing.provider_name = req.provider_name
        existing.api_base_url = req.api_base_url
        existing.api_key = req.api_key
        existing.selected_model = req.selected_model
        existing.updated_at = datetime.utcnow()
    else:
        config = AIConfig(
            provider_name=req.provider_name,
            api_base_url=req.api_base_url,
            api_key=req.api_key,
            selected_model=req.selected_model,
        )
        db.add(config)

    await db.commit()
    return {"message": "AI configuration saved successfully"}


@app.post("/api/ai-config/fetch-models")
async def fetch_models(
    req: AIConfigCreate,
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    try:
        models = await fetch_model_list(req.api_base_url, req.api_key)
        return {"models": models}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch models: {str(e)}")


# ===== Question Generation Routes =====

class GenerateQuestionsRequest(BaseModel):
    knowledge_point_id: int
    num_questions: int = 5
    is_diagnostic: bool = False


@app.post("/api/questions/generate")
async def generate_questions(
    req: GenerateQuestionsRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ("teacher", "admin"):
        raise HTTPException(status_code=403, detail="Only teachers can generate questions")

    result = await db.execute(select(KnowledgePoint).where(KnowledgePoint.id == req.knowledge_point_id))
    kp = result.scalar_one_or_none()
    if not kp:
        raise HTTPException(status_code=404, detail="Knowledge point not found")

    try:
        questions_data = await generate_questions_from_ai(
            db, kp.title, kp.content, req.num_questions, kp.difficulty, req.is_diagnostic
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")

    created_questions = []
    for q_data in questions_data:
        question = Question(
            knowledge_point_id=kp.id,
            question_text=q_data["question_text"],
            options=q_data["options"],
            correct_answer=q_data["correct_answer"],
            explanation=q_data.get("explanation", ""),
            difficulty=kp.difficulty,
            is_diagnostic=req.is_diagnostic,
        )
        db.add(question)
        created_questions.append(question)

    await db.commit()
    return {"message": f"Generated {len(created_questions)} questions", "count": len(created_questions)}


@app.get("/api/questions")
async def list_questions(
    knowledge_point_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(Question)
    if knowledge_point_id:
        query = query.where(Question.knowledge_point_id == knowledge_point_id)
    result = await db.execute(query.order_by(Question.created_at.desc()))
    questions = result.scalars().all()
    return [
        {
            "id": q.id, "question_text": q.question_text, "options": q.options,
            "correct_answer": q.correct_answer, "explanation": q.explanation,
            "difficulty": q.difficulty, "is_diagnostic": q.is_diagnostic,
            "knowledge_point_id": q.knowledge_point_id
        }
        for q in questions
    ]


# ===== Exam Routes =====

@app.post("/api/exams/diagnostic")
async def start_diagnostic_exam(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="Only students can take exams")

    existing = await db.execute(
        select(Exam).where(Exam.student_id == current_user.id, Exam.exam_type == "diagnostic", Exam.is_completed == True)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Diagnostic exam already completed")

    result = await db.execute(
        select(Question).where(Question.is_diagnostic == True).order_by(func.random()).limit(10)
    )
    questions = result.scalars().all()

    if len(questions) < 10:
        result = await db.execute(select(Question).order_by(func.random()).limit(10))
        questions = result.scalars().all()

    if not questions:
        raise HTTPException(status_code=400, detail="No questions available. Teacher needs to generate questions first.")

    exam = Exam(student_id=current_user.id, exam_type="diagnostic", total_questions=len(questions))
    db.add(exam)
    await db.commit()
    await db.refresh(exam)

    for q in questions:
        ea = ExamAnswer(exam_id=exam.id, question_id=q.id)
        db.add(ea)
    await db.commit()

    return {
        "exam_id": exam.id,
        "questions": [
            {"id": q.id, "question_text": q.question_text, "options": q.options, "knowledge_point_id": q.knowledge_point_id}
            for q in questions
        ]
    }


class SubmitExamRequest(BaseModel):
    exam_id: int
    answers: dict  # {question_id: answer}


@app.post("/api/exams/submit")
async def submit_exam(
    req: SubmitExamRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Exam).where(Exam.id == req.exam_id, Exam.student_id == current_user.id))
    exam = result.scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    if exam.is_completed:
        raise HTTPException(status_code=400, detail="Exam already submitted")

    correct_count = 0
    weak_kp_ids = []

    for q_id_str, answer in req.answers.items():
        q_id = int(q_id_str)
        q_result = await db.execute(select(Question).where(Question.id == q_id))
        question = q_result.scalar_one_or_none()
        if not question:
            continue

        is_correct = answer.upper() == question.correct_answer.upper()
        if is_correct:
            correct_count += 1
        else:
            weak_kp_ids.append(question.knowledge_point_id)

        ea_result = await db.execute(
            select(ExamAnswer).where(ExamAnswer.exam_id == exam.id, ExamAnswer.question_id == q_id)
        )
        ea = ea_result.scalar_one_or_none()
        if ea:
            ea.student_answer = answer
            ea.is_correct = is_correct

    exam.correct_count = correct_count
    exam.score = (correct_count / exam.total_questions) * 100 if exam.total_questions > 0 else 0
    exam.is_completed = True
    exam.completed_at = datetime.utcnow()

    for kp_id in weak_kp_ids:
        if kp_id is None:
            continue
        wp_result = await db.execute(
            select(WeakPoint).where(WeakPoint.student_id == current_user.id, WeakPoint.knowledge_point_id == kp_id)
        )
        wp = wp_result.scalar_one_or_none()
        if wp:
            wp.error_count += 1
            wp.attempt_count += 1
            wp.mastery_level = max(0, wp.mastery_level - 0.1)
            wp.updated_at = datetime.utcnow()
        else:
            wp = WeakPoint(
                student_id=current_user.id,
                knowledge_point_id=kp_id,
                error_count=1,
                attempt_count=1,
                mastery_level=0.3
            )
            db.add(wp)

    await db.commit()

    return {
        "score": exam.score,
        "correct_count": correct_count,
        "total_questions": exam.total_questions,
        "weak_knowledge_points": list(set(weak_kp_ids))
    }


@app.get("/api/exams/history")
async def get_exam_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Exam).where(Exam.student_id == current_user.id).order_by(Exam.started_at.desc())
    )
    exams = result.scalars().all()
    return [
        {
            "id": e.id, "exam_type": e.exam_type, "score": e.score,
            "total_questions": e.total_questions, "correct_count": e.correct_count,
            "is_completed": e.is_completed, "started_at": str(e.started_at),
            "completed_at": str(e.completed_at) if e.completed_at else None
        }
        for e in exams
    ]


@app.get("/api/exams/diagnostic-status")
async def diagnostic_status(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Exam).where(
            Exam.student_id == current_user.id,
            Exam.exam_type == "diagnostic",
            Exam.is_completed == True
        )
    )
    exam = result.scalar_one_or_none()
    return {"completed": exam is not None, "exam": {
        "id": exam.id, "score": exam.score, "correct_count": exam.correct_count,
        "total_questions": exam.total_questions
    } if exam else None}


# ===== Weak Points / Student Feedback Routes =====

@app.get("/api/weak-points")
async def get_weak_points(
    student_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role == "student":
        target_id = current_user.id
    elif student_id:
        target_id = student_id
    else:
        target_id = None

    query = select(WeakPoint)
    if target_id:
        query = query.where(WeakPoint.student_id == target_id)

    result = await db.execute(query)
    weak_points = result.scalars().all()

    response = []
    for wp in weak_points:
        kp_result = await db.execute(select(KnowledgePoint).where(KnowledgePoint.id == wp.knowledge_point_id))
        kp = kp_result.scalar_one_or_none()
        user_result = await db.execute(select(User).where(User.id == wp.student_id))
        student = user_result.scalar_one_or_none()
        response.append({
            "id": wp.id,
            "student_id": wp.student_id,
            "student_name": student.name if student else "Unknown",
            "knowledge_point_id": wp.knowledge_point_id,
            "knowledge_point_title": kp.title if kp else "Unknown",
            "error_count": wp.error_count,
            "attempt_count": wp.attempt_count,
            "mastery_level": wp.mastery_level,
        })

    return response


# ===== Teacher Dashboard Routes =====

@app.get("/api/teacher/students")
async def get_students(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ("teacher", "admin"):
        raise HTTPException(status_code=403, detail="Teachers only")

    result = await db.execute(select(User).where(User.role == "student"))
    students = result.scalars().all()

    student_data = []
    for s in students:
        exam_result = await db.execute(
            select(Exam).where(Exam.student_id == s.id, Exam.is_completed == True)
        )
        exams = exam_result.scalars().all()
        avg_score = sum(e.score for e in exams) / len(exams) if exams else 0

        wp_result = await db.execute(select(WeakPoint).where(WeakPoint.student_id == s.id))
        weak_count = len(wp_result.scalars().all())

        student_data.append({
            "id": s.id, "name": s.name, "username": s.username,
            "exam_count": len(exams), "avg_score": round(avg_score, 1),
            "weak_points_count": weak_count
        })

    return student_data


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
