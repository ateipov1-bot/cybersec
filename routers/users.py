from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import User, UserAchievement, Achievement
from auth import get_password_hash, verify_password, create_access_token, get_current_user_required, calculate_level, xp_for_next_level
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/api/users", tags=["users"])


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str = None


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str] = None
    role: str
    xp_points: int
    level: int
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


@router.post("/register", response_model=TokenResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if email exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Generate username from email (part before @)
    import re
    base_username = user_data.email.split('@')[0]
    base_username = re.sub(r'[^a-zA-Z0-9_]', '', base_username)  # Remove invalid chars

    # Ensure uniqueness by adding number if needed
    username = base_username
    counter = 1
    while db.query(User).filter(User.username == username).first():
        username = f"{base_username}{counter}"
        counter += 1

    # Create user
    user = User(
        email=user_data.email,
        username=username,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Create token
    access_token = create_access_token(data={"sub": user.id})

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


@router.post("/login", response_model=TokenResponse)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_data.email).first()

    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token(data={"sub": user.id})

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user_required)):
    return UserResponse.model_validate(current_user)


@router.get("/me/stats")
def get_user_stats(current_user: User = Depends(get_current_user_required), db: Session = Depends(get_db)):
    from models import Enrollment, QuizAttempt

    enrollments = db.query(Enrollment).filter(Enrollment.user_id == current_user.id).all()
    completed_courses = len([e for e in enrollments if e.completed_at])
    quiz_attempts = db.query(QuizAttempt).filter(QuizAttempt.user_id == current_user.id).all()
    passed_quizzes = len([q for q in quiz_attempts if q.passed])
    achievements = db.query(UserAchievement).filter(UserAchievement.user_id == current_user.id).all()

    return {
        "xp_points": current_user.xp_points,
        "level": current_user.level,
        "xp_for_next_level": xp_for_next_level(current_user.level),
        "courses_enrolled": len(enrollments),
        "courses_completed": completed_courses,
        "quizzes_attempted": len(quiz_attempts),
        "quizzes_passed": passed_quizzes,
        "achievements_count": len(achievements)
    }


@router.get("/leaderboard")
def get_leaderboard(limit: int = 10, db: Session = Depends(get_db)):
    # Sort by XP descending, then by ID ascending (earlier registered = higher rank if same XP)
    users = db.query(User).order_by(User.xp_points.desc(), User.id.asc()).limit(limit).all()

    return [
        {
            "rank": idx + 1,
            "username": user.username,
            "xp_points": user.xp_points,
            "level": user.level,
            "avatar_url": user.avatar_url
        }
        for idx, user in enumerate(users)
    ]


@router.get("/me/achievements")
def get_user_achievements(current_user: User = Depends(get_current_user_required), db: Session = Depends(get_db)):
    user_achievements = db.query(UserAchievement).filter(
        UserAchievement.user_id == current_user.id
    ).all()

    earned_ids = [ua.achievement_id for ua in user_achievements]
    all_achievements = db.query(Achievement).all()

    return [
        {
            "id": ach.id,
            "name": ach.name,
            "description": ach.description,
            "icon": ach.icon,
            "category": ach.category,
            "xp_reward": ach.xp_reward,
            "earned": ach.id in earned_ids,
            "earned_at": next((ua.earned_at for ua in user_achievements if ua.achievement_id == ach.id), None)
        }
        for ach in all_achievements
    ]
