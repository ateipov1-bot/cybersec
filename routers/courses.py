from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import Course, Module, Lesson, Enrollment, User
from auth import get_current_user_required, get_current_user
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/api/courses", tags=["courses"])


class CourseResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    difficulty: Optional[str] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    xp_reward: int
    duration_hours: int
    is_published: bool

    class Config:
        from_attributes = True


class ModuleResponse(BaseModel):
    id: int
    title: str
    description: str = None
    order: int

    class Config:
        from_attributes = True


class LessonResponse(BaseModel):
    id: int
    title: str
    content: str = None
    lesson_type: str = None
    order: int
    xp_reward: int

    class Config:
        from_attributes = True


@router.get("/", response_model=List[CourseResponse])
def get_courses(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Course).filter(Course.is_published == True)

    if category:
        query = query.filter(Course.category == category)
    if difficulty:
        query = query.filter(Course.difficulty == difficulty)

    return query.all()


@router.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    categories = db.query(Course.category).distinct().all()
    return [c[0] for c in categories if c[0]]


@router.get("/{course_id}")
def get_course(course_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Check enrollment
    is_enrolled = False
    progress = 0
    if current_user:
        enrollment = db.query(Enrollment).filter(
            Enrollment.user_id == current_user.id,
            Enrollment.course_id == course_id
        ).first()
        if enrollment:
            is_enrolled = True
            progress = enrollment.progress_percent

    # Get modules with lessons
    modules_data = []
    for module in course.modules:
        lessons_data = [
            {
                "id": lesson.id,
                "title": lesson.title,
                "lesson_type": lesson.lesson_type,
                "order": lesson.order,
                "xp_reward": lesson.xp_reward,
                "has_quiz": lesson.quiz is not None,
                "quiz_xp": lesson.quiz.xp_reward if lesson.quiz else 0
            }
            for lesson in module.lessons
        ]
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
        "image_url": course.image_url,
        "xp_reward": course.xp_reward,
        "duration_hours": course.duration_hours,
        "is_enrolled": is_enrolled,
        "progress": progress,
        "modules": modules_data
    }


@router.post("/{course_id}/enroll")
def enroll_course(course_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_required)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Check if already enrolled
    existing = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id,
        Enrollment.course_id == course_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled in this course")

    enrollment = Enrollment(
        user_id=current_user.id,
        course_id=course_id
    )
    db.add(enrollment)
    db.commit()

    return {"message": "Successfully enrolled", "course_id": course_id}


@router.get("/{course_id}/lessons/{lesson_id}")
def get_lesson(
    course_id: int,
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required)
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    # Verify the lesson belongs to the course
    module = lesson.module
    if module.course_id != course_id:
        raise HTTPException(status_code=404, detail="Lesson not found in this course")

    # Check enrollment
    enrollment = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id,
        Enrollment.course_id == course_id
    ).first()

    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled in this course")

    return {
        "id": lesson.id,
        "title": lesson.title,
        "content": lesson.content,
        "lesson_type": lesson.lesson_type,
        "xp_reward": lesson.xp_reward,
        "has_quiz": lesson.quiz is not None,
        "quiz_id": lesson.quiz.id if lesson.quiz else None
    }


@router.get("/enrolled/list")
def get_enrolled_courses(db: Session = Depends(get_db), current_user: User = Depends(get_current_user_required)):
    enrollments = db.query(Enrollment).filter(Enrollment.user_id == current_user.id).all()

    return [
        {
            "id": e.course.id,
            "title": e.course.title,
            "description": e.course.description,
            "difficulty": e.course.difficulty,
            "category": e.course.category,
            "image_url": e.course.image_url,
            "progress": e.progress_percent,
            "enrolled_at": e.enrolled_at,
            "completed_at": e.completed_at
        }
        for e in enrollments
    ]
