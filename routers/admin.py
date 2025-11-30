"""
Admin router - управление курсами для администраторов
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import User, Course, Module, Lesson, Quiz, Question, Answer
from auth import get_current_user_required
from pydantic import BaseModel

router = APIRouter(prefix="/api/admin", tags=["admin"])


# ========== Pydantic Models ==========

class AnswerCreate(BaseModel):
    text: str
    is_correct: bool = False


class QuestionCreate(BaseModel):
    text: str
    question_type: str = "single"
    points: int = 10
    explanation: str = ""
    answers: List[AnswerCreate]


class QuizCreate(BaseModel):
    title: str
    description: str = ""
    time_limit_minutes: int = 5
    passing_score: int = 60
    xp_reward: int = 50
    questions: List[QuestionCreate]


class LessonCreate(BaseModel):
    title: str
    content: str = ""
    lesson_type: str = "text"
    xp_reward: int = 10
    quiz: Optional[QuizCreate] = None


class ModuleCreate(BaseModel):
    title: str
    description: str = ""
    lessons: List[LessonCreate]


class CourseCreate(BaseModel):
    title: str
    description: str = ""
    difficulty: str = "beginner"
    category: str = "network"
    xp_reward: int = 100
    duration_hours: int = 2
    modules: List[ModuleCreate]


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    difficulty: Optional[str] = None
    category: Optional[str] = None
    xp_reward: Optional[int] = None
    duration_hours: Optional[int] = None
    is_published: Optional[bool] = None


# ========== Helper Functions ==========

def require_admin(current_user: User = Depends(get_current_user_required)) -> User:
    """Check if current user is admin"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещён. Требуются права администратора."
        )
    return current_user


# ========== Course CRUD ==========

@router.get("/courses")
def get_all_courses(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Get all courses (including unpublished)"""
    courses = db.query(Course).all()
    return [
        {
            "id": c.id,
            "title": c.title,
            "description": c.description,
            "difficulty": c.difficulty,
            "category": c.category,
            "xp_reward": c.xp_reward,
            "duration_hours": c.duration_hours,
            "is_published": c.is_published,
            "modules_count": len(c.modules),
            "created_at": c.created_at
        }
        for c in courses
    ]


@router.post("/courses")
def create_course(
    course_data: CourseCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Create a new course with modules, lessons, quizzes"""
    # Create course
    course = Course(
        title=course_data.title,
        description=course_data.description,
        difficulty=course_data.difficulty,
        category=course_data.category,
        xp_reward=course_data.xp_reward,
        duration_hours=course_data.duration_hours,
        is_published=True
    )
    db.add(course)
    db.flush()

    # Create modules
    for mod_idx, mod_data in enumerate(course_data.modules):
        module = Module(
            course_id=course.id,
            title=mod_data.title,
            description=mod_data.description,
            order=mod_idx + 1
        )
        db.add(module)
        db.flush()

        # Create lessons
        for les_idx, les_data in enumerate(mod_data.lessons):
            lesson = Lesson(
                module_id=module.id,
                title=les_data.title,
                content=les_data.content,
                lesson_type=les_data.lesson_type,
                order=les_idx + 1,
                xp_reward=les_data.xp_reward
            )
            db.add(lesson)
            db.flush()

            # Create quiz if provided
            if les_data.quiz:
                quiz = Quiz(
                    lesson_id=lesson.id,
                    title=les_data.quiz.title,
                    description=les_data.quiz.description,
                    time_limit_minutes=les_data.quiz.time_limit_minutes,
                    passing_score=les_data.quiz.passing_score,
                    xp_reward=les_data.quiz.xp_reward
                )
                db.add(quiz)
                db.flush()

                # Create questions
                for q_idx, q_data in enumerate(les_data.quiz.questions):
                    question = Question(
                        quiz_id=quiz.id,
                        text=q_data.text,
                        question_type=q_data.question_type,
                        order=q_idx + 1,
                        points=q_data.points,
                        explanation=q_data.explanation
                    )
                    db.add(question)
                    db.flush()

                    # Create answers
                    for ans_data in q_data.answers:
                        answer = Answer(
                            question_id=question.id,
                            text=ans_data.text,
                            is_correct=ans_data.is_correct
                        )
                        db.add(answer)

    db.commit()
    return {"message": "Курс успешно создан", "course_id": course.id}


@router.get("/courses/{course_id}")
def get_course_details(
    course_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Get full course details for editing"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Курс не найден")

    modules_data = []
    for module in course.modules:
        lessons_data = []
        for lesson in module.lessons:
            lesson_info = {
                "id": lesson.id,
                "title": lesson.title,
                "content": lesson.content,
                "lesson_type": lesson.lesson_type,
                "order": lesson.order,
                "xp_reward": lesson.xp_reward,
                "quiz": None
            }
            if lesson.quiz:
                questions_data = []
                for q in lesson.quiz.questions:
                    questions_data.append({
                        "id": q.id,
                        "text": q.text,
                        "question_type": q.question_type,
                        "points": q.points,
                        "explanation": q.explanation,
                        "answers": [
                            {"id": a.id, "text": a.text, "is_correct": a.is_correct}
                            for a in q.answers
                        ]
                    })
                lesson_info["quiz"] = {
                    "id": lesson.quiz.id,
                    "title": lesson.quiz.title,
                    "description": lesson.quiz.description,
                    "time_limit_minutes": lesson.quiz.time_limit_minutes,
                    "passing_score": lesson.quiz.passing_score,
                    "xp_reward": lesson.quiz.xp_reward,
                    "questions": questions_data
                }
            lessons_data.append(lesson_info)

        modules_data.append({
            "id": module.id,
            "title": module.title,
            "description": module.description,
            "order": module.order,
            "lessons": lessons_data
        })

    return {
        "id": course.id,
        "title": course.title,
        "description": course.description,
        "difficulty": course.difficulty,
        "category": course.category,
        "xp_reward": course.xp_reward,
        "duration_hours": course.duration_hours,
        "is_published": course.is_published,
        "created_at": course.created_at,
        "modules": modules_data
    }


@router.put("/courses/{course_id}")
def update_course(
    course_id: int,
    course_data: CourseUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Update course basic info"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Курс не найден")

    if course_data.title is not None:
        course.title = course_data.title
    if course_data.description is not None:
        course.description = course_data.description
    if course_data.difficulty is not None:
        course.difficulty = course_data.difficulty
    if course_data.category is not None:
        course.category = course_data.category
    if course_data.xp_reward is not None:
        course.xp_reward = course_data.xp_reward
    if course_data.duration_hours is not None:
        course.duration_hours = course_data.duration_hours
    if course_data.is_published is not None:
        course.is_published = course_data.is_published

    db.commit()
    return {"message": "Курс обновлён"}


@router.delete("/courses/{course_id}")
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Delete a course and all related data"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Курс не найден")

    # Delete all related data (cascade)
    for module in course.modules:
        for lesson in module.lessons:
            if lesson.quiz:
                for question in lesson.quiz.questions:
                    db.query(Answer).filter(Answer.question_id == question.id).delete()
                db.query(Question).filter(Question.quiz_id == lesson.quiz.id).delete()
                db.delete(lesson.quiz)
            db.delete(lesson)
        db.delete(module)

    db.delete(course)
    db.commit()
    return {"message": "Курс удалён"}


# ========== Module CRUD ==========

@router.post("/courses/{course_id}/modules")
def add_module(
    course_id: int,
    module_data: ModuleCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Add a module to existing course"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Курс не найден")

    # Get next order number
    max_order = max([m.order for m in course.modules], default=0)

    module = Module(
        course_id=course_id,
        title=module_data.title,
        description=module_data.description,
        order=max_order + 1
    )
    db.add(module)
    db.flush()

    # Add lessons
    for les_idx, les_data in enumerate(module_data.lessons):
        lesson = Lesson(
            module_id=module.id,
            title=les_data.title,
            content=les_data.content,
            lesson_type=les_data.lesson_type,
            order=les_idx + 1,
            xp_reward=les_data.xp_reward
        )
        db.add(lesson)
        db.flush()

        if les_data.quiz:
            quiz = Quiz(
                lesson_id=lesson.id,
                title=les_data.quiz.title,
                description=les_data.quiz.description,
                time_limit_minutes=les_data.quiz.time_limit_minutes,
                passing_score=les_data.quiz.passing_score,
                xp_reward=les_data.quiz.xp_reward
            )
            db.add(quiz)
            db.flush()

            for q_idx, q_data in enumerate(les_data.quiz.questions):
                question = Question(
                    quiz_id=quiz.id,
                    text=q_data.text,
                    question_type=q_data.question_type,
                    order=q_idx + 1,
                    points=q_data.points,
                    explanation=q_data.explanation
                )
                db.add(question)
                db.flush()

                for ans_data in q_data.answers:
                    db.add(Answer(
                        question_id=question.id,
                        text=ans_data.text,
                        is_correct=ans_data.is_correct
                    ))

    db.commit()
    return {"message": "Модуль добавлен", "module_id": module.id}


@router.delete("/modules/{module_id}")
def delete_module(
    module_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Delete a module"""
    module = db.query(Module).filter(Module.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Модуль не найден")

    for lesson in module.lessons:
        if lesson.quiz:
            for question in lesson.quiz.questions:
                db.query(Answer).filter(Answer.question_id == question.id).delete()
            db.query(Question).filter(Question.quiz_id == lesson.quiz.id).delete()
            db.delete(lesson.quiz)
        db.delete(lesson)
    db.delete(module)
    db.commit()
    return {"message": "Модуль удалён"}


# ========== Stats ==========

@router.get("/stats")
def get_admin_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Get platform statistics"""
    from models import Enrollment, QuizAttempt

    total_users = db.query(User).count()
    total_courses = db.query(Course).count()
    total_enrollments = db.query(Enrollment).count()
    total_quiz_attempts = db.query(QuizAttempt).count()
    passed_quizzes = db.query(QuizAttempt).filter(QuizAttempt.passed == True).count()

    return {
        "total_users": total_users,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "total_quiz_attempts": total_quiz_attempts,
        "passed_quizzes": passed_quizzes,
        "pass_rate": round(passed_quizzes / total_quiz_attempts * 100, 1) if total_quiz_attempts > 0 else 0
    }


# ========== User Management ==========

@router.get("/users")
def get_all_users(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Get all users"""
    users = db.query(User).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "username": u.username,
            "full_name": u.full_name,
            "role": u.role,
            "xp_points": u.xp_points,
            "level": u.level,
            "is_active": u.is_active,
            "created_at": u.created_at
        }
        for u in users
    ]


@router.put("/users/{user_id}/role")
def change_user_role(
    user_id: int,
    role: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Change user role"""
    if role not in ["student", "instructor", "admin"]:
        raise HTTPException(status_code=400, detail="Недопустимая роль")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    user.role = role
    db.commit()
    return {"message": f"Роль пользователя изменена на {role}"}
