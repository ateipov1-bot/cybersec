"""
CyberSec Academy - Геймификационная платформа для обучения кибербезопасности
"""
from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from database import engine, Base, get_db
from routers import users, courses, quizzes, admin
from seed_data import seed_database

# Create tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="CyberSec Academy",
    description="Геймификационная платформа для обучения кибербезопасности",
    version="1.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Include routers
app.include_router(users.router)
app.include_router(courses.router)
app.include_router(quizzes.router)
app.include_router(admin.router)


# ========== HTML Pages ==========

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/courses", response_class=HTMLResponse)
async def courses_page(request: Request):
    return templates.TemplateResponse("courses.html", {"request": request})


@app.get("/courses/{course_id}", response_class=HTMLResponse)
async def course_detail_page(request: Request, course_id: int):
    return templates.TemplateResponse("course_detail.html", {"request": request})


@app.get("/leaderboard", response_class=HTMLResponse)
async def leaderboard_page(request: Request):
    return templates.TemplateResponse("leaderboard.html", {"request": request})


@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})


# ========== Startup Event ==========

@app.on_event("startup")
async def startup_event():
    """Initialize database with seed data on startup"""
    print("🚀 Запуск CyberSec Academy...")
    seed_database()
    print("✅ Сервер запущен!")
    print("🌐 Откройте http://localhost:8000 в браузере")


# ========== Run Server ==========

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
