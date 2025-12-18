"""Seed script for CyberSec Academy demo data."""

from datetime import datetime
from typing import List, Dict

import bcrypt

from database import SessionLocal, engine, Base
from models import (
    User,
    Course,
    Module,
    Lesson,
    Quiz,
    Question,
    Answer,
    Achievement,
)


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def create_admin_and_students(db):
    """Create admin and a few demo students."""
    admin_user = User(
        email="admin@cybersec.local",
        username="admin",
        hashed_password=get_password_hash("admin123"),
        full_name="Admin User",
        role="admin",
    )
    students = [
        User(
            email="student1@test.local",
            username="student1",
            hashed_password=get_password_hash("student123"),
            full_name="Student One",
            role="student",
            xp_points=150,
            level=2,
        ),
        User(
            email="student2@test.local",
            username="student2",
            hashed_password=get_password_hash("student123"),
            full_name="Student Two",
            role="student",
            xp_points=320,
            level=3,
        ),
        User(
            email="student3@test.local",
            username="student3",
            hashed_password=get_password_hash("student123"),
            full_name="Student Three",
            role="student",
            xp_points=75,
            level=1,
        ),
    ]

    db.add(admin_user)
    for s in students:
        db.add(s)

    print("Создан админ: admin / admin123")
    print("Созданы студенты: student1, student2, student3 (пароль: student123)")


def create_achievements(db):
    achievements = [
        Achievement(
            name="Первый квиз",
            description="Пройди первый квиз",
            icon="🏅",
            category="quiz",
            condition_type="quizzes_passed",
            condition_value=1,
            xp_reward=25,
        ),
        Achievement(
            name="100 XP",
            description="Накопи 100 XP",
            icon="⚡",
            category="xp",
            condition_type="xp_earned",
            condition_value=100,
            xp_reward=25,
        ),
        Achievement(
            name="Уровень 2",
            description="Достигни уровня 2",
            icon="🎯",
            category="level",
            condition_type="level_reached",
            condition_value=2,
            xp_reward=20,
        ),
    ]
    for ach in achievements:
        db.add(ach)


def create_course_with_modules(
    db, title: str, description: str, category: str, difficulty: str, modules: List[str]
):
    course = Course(
        title=title,
        description=description,
        difficulty=difficulty,
        category=category,
        xp_reward=100,
        duration_hours=4,
        created_at=datetime.utcnow(),
        is_published=True,
    )
    db.add(course)
    db.flush()

    for mod_idx, mod_title in enumerate(modules):
        module = Module(
            course_id=course.id,
            title=mod_title,
            description=f"Ключевые темы: {mod_title.lower()}.",
            order=mod_idx + 1,
        )
        db.add(module)
        db.flush()

        lesson = Lesson(
            module_id=module.id,
            title=f"{mod_title} — основы",
            content=f"<h2>{mod_title}</h2><p>Краткий конспект по теме {mod_title.lower()}.</p>",
            lesson_type="text",
            order=1,
            xp_reward=10,
        )
        db.add(lesson)

    print(f"Создан курс '{title}' с {len(modules)} модулями (категория: {category}).")
    return course


def seed_database():
    # Create tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Skip if data already exists
        if db.query(Course).first():
            print("Данные уже есть, пропускаем сидинг.")
            return

        print("Сидируем базу демо-данными...")

        # Users
        create_admin_and_students(db)

        # Achievements
        create_achievements(db)

        # Courses (6 разных категорий, по 5-6 модулей)
        courses_data: List[Dict] = [
            {
                "title": "Network Defense Fundamentals",
                "description": "Основы сетевой безопасности и базовой защиты инфраструктуры.",
                "category": "network",
                "difficulty": "beginner",
                "modules": [
                    "TCP/IP и модели сетей",
                    "Wireshark и анализ трафика",
                    "Сегментация и VLAN",
                    "Брандмауэры и ACL",
                    "IDS/IPS и базовый мониторинг",
                    "Базовая защита Wi-Fi",
                ],
            },
            {
                "title": "Web Security Essentials",
                "description": "Ключевые веб-уязвимости и их предотвращение.",
                "category": "web",
                "difficulty": "intermediate",
                "modules": [
                    "HTTP и куки",
                    "Аутентификация и сессии",
                    "XSS и Content Security Policy",
                    "SQL Injection и ORM",
                    "CSRF и защита запросов",
                ],
            },
            {
                "title": "Cryptography Basics",
                "description": "Прикладная криптография: симметричное и асимметричное шифрование.",
                "category": "crypto",
                "difficulty": "beginner",
                "modules": [
                    "Понятия шифрования и терминология",
                    "Симметричные алгоритмы",
                    "Асимметричные алгоритмы и PKI",
                    "Хэширование и контроль целостности",
                    "Безопасное хранение паролей",
                ],
            },
            {
                "title": "Incident Response Starter",
                "description": "Базовый цикл реагирования на инциденты.",
                "category": "incident-response",
                "difficulty": "intermediate",
                "modules": [
                    "Подготовка и плейбуки",
                    "Детектирование и триаж",
                    "Изоляция и сдерживание",
                    "Устранение и восстановление",
                    "Пост-инцидентный разбор",
                ],
            },
            {
                "title": "Cloud Security Foundations",
                "description": "Основы безопасности в облаке: идентичности, сети и данные.",
                "category": "cloud",
                "difficulty": "intermediate",
                "modules": [
                    "Облачные модели и shared responsibility",
                    "Identity and Access Management",
                    "Сетевые контроли в облаке",
                    "Безопасность хранилищ и шифрование",
                    "Журналы, мониторинг и алерты",
                ],
            },
            {
                "title": "Malware Analysis Intro",
                "description": "Введение в анализ вредоносного ПО.",
                "category": "reverse",
                "difficulty": "advanced",
                "modules": [
                    "Типы вредоносного ПО",
                    "Среды песочницы и безоп. стенды",
                    "Статический анализ базовый",
                    "Динамический анализ базовый",
                    "Артефакты и IOC",
                ],
            },
            {
                "title": "Цифровая форензика",
                "description": "Базовые подходы к сбору и анализу цифровых артефактов.",
                "category": "forensics",
                "difficulty": "intermediate",
                "modules": [
                    "Методология и цепочка сохранности",
                    "Сбор образов и работа с дисками",
                    "Артефакты ОС и журналирование",
                    "Анализ сетевых артефактов",
                    "Анализ памяти (RAM)",
                    "Отчётность и документирование",
                ],
            },
            {
                "title": "Анализ малвари",
                "description": "Глубже в анализ вредоносного ПО: инструменты и техники.",
                "category": "malware",
                "difficulty": "advanced",
                "modules": [
                    "Классификация и таксономия угроз",
                    "Инструменты статического анализа",
                    "Инструменты динамического анализа",
                    "Песочницы и анти-анализ",
                    "Реверс-инжиниринг и упаковщики",
                    "IOC и YARA-правила",
                ],
            },
            {
                "title": "Социальная инженерия",
                "description": "Тактики социального воздействия и противодействие.",
                "category": "social-engineering",
                "difficulty": "beginner",
                "modules": [
                    "Психология влияния",
                    "Фишинг и спиар-фишинг",
                    "Вишинг и смс-фрод",
                    "Физические обходы и tailgating",
                    "OSINT для подготовки атак",
                    "Обучение и повышение осведомлённости",
                ],
            },
        ]

        for course_def in courses_data:
            create_course_with_modules(
                db,
                title=course_def["title"],
                description=course_def["description"],
                category=course_def["category"],
                difficulty=course_def["difficulty"],
                modules=course_def["modules"],
            )

        db.commit()
        print("Сидинг завершен. Создано 6 курсов по разным категориям.")
        print("Админ: admin@cybersec.local / admin123")
    except Exception as e:
        db.rollback()
        print(f"Ошибка сидинга: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
