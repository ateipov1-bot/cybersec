from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from database import get_db
from models import Quiz, Question, Answer, QuizAttempt, User, UserAchievement, Achievement, Enrollment, Lesson
from auth import get_current_user_required, calculate_level
from pydantic import BaseModel
from datetime import datetime, timedelta

DAILY_ATTEMPT_LIMIT = 3  # Maximum attempts per quiz per day

router = APIRouter(prefix="/api/quizzes", tags=["quizzes"])


class AnswerSubmit(BaseModel):
    question_id: int
    answer_id: int


class QuizSubmit(BaseModel):
    answers: List[AnswerSubmit]


@router.get("/{quiz_id}")
def get_quiz(quiz_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_required)):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    questions_data = []
    for question in quiz.questions:
        answers_data = [
            {
                "id": answer.id,
                "text": answer.text
            }
            for answer in question.answers
        ]
        questions_data.append({
            "id": question.id,
            "text": question.text,
            "question_type": question.question_type,
            "points": question.points,
            "answers": answers_data
        })

    return {
        "id": quiz.id,
        "title": quiz.title,
        "description": quiz.description,
        "time_limit_minutes": quiz.time_limit_minutes,
        "passing_score": quiz.passing_score,
        "xp_reward": quiz.xp_reward,
        "questions": questions_data
    }


@router.post("/{quiz_id}/submit")
def submit_quiz(
    quiz_id: int,
    submission: QuizSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required)
):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    # Check daily attempt limit (3 attempts per day)
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_attempts = db.query(QuizAttempt).filter(
        QuizAttempt.user_id == current_user.id,
        QuizAttempt.quiz_id == quiz_id,
        QuizAttempt.completed_at >= today_start
    ).count()

    if today_attempts >= DAILY_ATTEMPT_LIMIT:
        raise HTTPException(
            status_code=429,
            detail=f"Вы исчерпали лимит попыток ({DAILY_ATTEMPT_LIMIT}) на сегодня. Попробуйте завтра."
        )

    # Calculate score
    total_points = 0
    earned_points = 0
    results = []

    for answer_submit in submission.answers:
        question = db.query(Question).filter(Question.id == answer_submit.question_id).first()
        if not question:
            continue

        total_points += question.points
        answer = db.query(Answer).filter(Answer.id == answer_submit.answer_id).first()

        is_correct = answer and answer.is_correct
        if is_correct:
            earned_points += question.points

        correct_answer = db.query(Answer).filter(
            Answer.question_id == question.id,
            Answer.is_correct == True
        ).first()

        results.append({
            "question_id": question.id,
            "question_text": question.text,
            "selected_answer_id": answer_submit.answer_id,
            "correct_answer_id": correct_answer.id if correct_answer else None,
            "correct_answer_text": correct_answer.text if correct_answer else None,
            "is_correct": is_correct,
            "explanation": question.explanation,
            "points_earned": question.points if is_correct else 0
        })

    score = (earned_points / total_points * 100) if total_points > 0 else 0
    passed = score >= quiz.passing_score

    # Get best previous score for this quiz
    best_previous = db.query(func.max(QuizAttempt.score)).filter(
        QuizAttempt.user_id == current_user.id,
        QuizAttempt.quiz_id == quiz_id
    ).scalar() or 0

    # XP logic: only award XP if score improved
    xp_earned = 0
    score_improved = score > best_previous

    if score_improved and passed:
        # Award XP proportional to improvement (or full XP on first pass)
        if best_previous == 0:
            xp_earned = quiz.xp_reward  # First successful attempt
        else:
            # Partial XP for improvement (proportional to score increase)
            improvement_percent = (score - best_previous) / 100
            xp_earned = int(quiz.xp_reward * improvement_percent * 0.5)  # 50% of proportional reward

    # Save attempt
    attempt = QuizAttempt(
        user_id=current_user.id,
        quiz_id=quiz_id,
        score=score,
        passed=passed,
        completed_at=datetime.utcnow(),
        xp_earned=xp_earned
    )
    db.add(attempt)
    db.flush()

    # Update user XP
    current_user.xp_points += xp_earned
    current_user.level = calculate_level(current_user.xp_points)

    # Check for achievements
    new_achievements = check_achievements(current_user, db)

    # Update course progress if quiz passed
    if passed:
        update_course_progress(quiz, current_user, db)

    db.commit()

    # Calculate remaining attempts today
    remaining_attempts = DAILY_ATTEMPT_LIMIT - today_attempts - 1

    return {
        "score": round(score, 1),
        "passed": passed,
        "passing_score": quiz.passing_score,
        "xp_earned": xp_earned,
        "total_xp": current_user.xp_points,
        "new_level": current_user.level,
        "results": results,
        "new_achievements": new_achievements,
        "score_improved": score_improved,
        "best_score": round(max(score, best_previous), 1),
        "remaining_attempts_today": remaining_attempts
    }


@router.get("/{quiz_id}/attempts")
def get_quiz_attempts(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_required)
):
    attempts = db.query(QuizAttempt).filter(
        QuizAttempt.quiz_id == quiz_id,
        QuizAttempt.user_id == current_user.id
    ).order_by(QuizAttempt.started_at.desc()).all()

    return [
        {
            "id": a.id,
            "score": a.score,
            "passed": a.passed,
            "xp_earned": a.xp_earned,
            "started_at": a.started_at,
            "completed_at": a.completed_at
        }
        for a in attempts
    ]


def check_achievements(user: User, db: Session) -> List[dict]:
    """Check and award achievements based on user progress"""
    new_achievements = []

    # Get user stats
    from models import QuizAttempt, Enrollment

    quiz_attempts = db.query(QuizAttempt).filter(QuizAttempt.user_id == user.id).all()
    passed_quizzes = len([q for q in quiz_attempts if q.passed])
    enrollments = db.query(Enrollment).filter(Enrollment.user_id == user.id).all()
    completed_courses = len([e for e in enrollments if e.completed_at])

    # Get all achievements
    achievements = db.query(Achievement).all()
    earned_achievement_ids = [
        ua.achievement_id for ua in
        db.query(UserAchievement).filter(UserAchievement.user_id == user.id).all()
    ]

    for achievement in achievements:
        if achievement.id in earned_achievement_ids:
            continue

        earned = False

        if achievement.condition_type == "quizzes_passed" and passed_quizzes >= achievement.condition_value:
            earned = True
        elif achievement.condition_type == "courses_completed" and completed_courses >= achievement.condition_value:
            earned = True
        elif achievement.condition_type == "xp_earned" and user.xp_points >= achievement.condition_value:
            earned = True
        elif achievement.condition_type == "level_reached" and user.level >= achievement.condition_value:
            earned = True

        if earned:
            user_achievement = UserAchievement(
                user_id=user.id,
                achievement_id=achievement.id
            )
            db.add(user_achievement)
            user.xp_points += achievement.xp_reward

            new_achievements.append({
                "id": achievement.id,
                "name": achievement.name,
                "description": achievement.description,
                "icon": achievement.icon,
                "xp_reward": achievement.xp_reward
            })

    return new_achievements


def update_course_progress(quiz: Quiz, user: User, db: Session):
    """Update course progress after completing a quiz"""
    # Get lesson and course from quiz
    lesson = quiz.lesson
    if not lesson:
        return

    module = lesson.module
    if not module:
        return

    course = module.course
    if not course:
        return

    # Find enrollment
    enrollment = db.query(Enrollment).filter(
        Enrollment.user_id == user.id,
        Enrollment.course_id == course.id
    ).first()

    if not enrollment:
        return

    # Calculate progress: count passed quizzes / total quizzes in course
    total_quizzes = 0
    passed_quizzes = 0

    for mod in course.modules:
        for les in mod.lessons:
            if les.quiz:
                total_quizzes += 1
                # Check if user passed this quiz
                attempt = db.query(QuizAttempt).filter(
                    QuizAttempt.user_id == user.id,
                    QuizAttempt.quiz_id == les.quiz.id,
                    QuizAttempt.passed == True
                ).first()
                if attempt:
                    passed_quizzes += 1

    if total_quizzes > 0:
        enrollment.progress_percent = (passed_quizzes / total_quizzes) * 100

        # Mark course as completed if 100% and award course completion XP
        if enrollment.progress_percent >= 100 and enrollment.completed_at is None:
            enrollment.completed_at = datetime.utcnow()
            # Award course completion bonus XP
            user.xp_points += course.xp_reward
            user.level = calculate_level(user.xp_points)
