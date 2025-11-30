"""
Скрипт для заполнения базы данных тестовыми данными
"""
from database import SessionLocal, engine, Base
from models import User, Course, Module, Lesson, Quiz, Question, Answer, Achievement
import bcrypt

def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def seed_database():
    # Create tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Check if data already exists
        if db.query(Course).first():
            print("База данных уже содержит данные. Пропускаем заполнение.")
            return

        print("Заполнение базы данных...")

        # ========== Create Admin User ==========
        admin_user = User(
            email="admin@cybersec.local",
            username="admin",
            hashed_password=get_password_hash("admin123"),
            full_name="Администратор",
            role="admin"
        )
        db.add(admin_user)
        print("👤 Создан администратор: admin / admin123")

        # ========== Create Test Students ==========
        student1 = User(
            email="student1@test.local",
            username="student1",
            hashed_password=get_password_hash("student123"),
            full_name="Иван Петров",
            role="student",
            xp_points=150,
            level=2
        )
        db.add(student1)

        student2 = User(
            email="student2@test.local",
            username="student2",
            hashed_password=get_password_hash("student123"),
            full_name="Мария Сидорова",
            role="student",
            xp_points=320,
            level=3
        )
        db.add(student2)

        student3 = User(
            email="student3@test.local",
            username="student3",
            hashed_password=get_password_hash("student123"),
            full_name="Алексей Козлов",
            role="student",
            xp_points=75,
            level=1
        )
        db.add(student3)

        print("👥 Созданы тестовые студенты: student1, student2, student3 (пароль: student123)")

        # ========== Create Achievements ==========
        achievements = [
            Achievement(
                name="Первые шаги",
                description="Пройти первый тест",
                icon="🎯",
                category="quiz",
                condition_type="quizzes_passed",
                condition_value=1,
                xp_reward=25
            ),
            Achievement(
                name="Набрал 100 XP",
                description="Заработать 100 очков опыта",
                icon="⭐",
                category="xp",
                condition_type="xp_earned",
                condition_value=100,
                xp_reward=25
            ),
            Achievement(
                name="Уровень 2",
                description="Достичь 2 уровня",
                icon="🔥",
                category="level",
                condition_type="level_reached",
                condition_value=2,
                xp_reward=20
            ),
        ]

        for achievement in achievements:
            db.add(achievement)

        # ========== Create Demo Course ==========
        course = Course(
            title="Основы кибербезопасности",
            description="Базовый курс по основам информационной безопасности. Изучите основные угрозы и методы защиты.",
            difficulty="beginner",
            category="network",
            xp_reward=100,
            duration_hours=2
        )
        db.add(course)
        db.flush()

        module = Module(
            course_id=course.id,
            title="Введение в кибербезопасность",
            description="Основные понятия и термины",
            order=1
        )
        db.add(module)
        db.flush()

        lesson = Lesson(
            module_id=module.id,
            title="Основные угрозы безопасности",
            content="""
            <h2>Основные киберугрозы</h2>
            <p>Кибербезопасность — это практика защиты систем, сетей и программ от цифровых атак.</p>

            <h3>Типы угроз:</h3>
            <ul>
                <li><strong>Фишинг</strong> — попытка получить конфиденциальные данные путём обмана</li>
                <li><strong>Вредоносное ПО (Malware)</strong> — вирусы, трояны, шифровальщики</li>
                <li><strong>DDoS-атаки</strong> — перегрузка сервера запросами</li>
                <li><strong>SQL-инъекции</strong> — внедрение вредоносного кода в запросы к БД</li>
            </ul>

            <h3>Базовые меры защиты:</h3>
            <ul>
                <li>Использование сложных паролей</li>
                <li>Двухфакторная аутентификация (2FA)</li>
                <li>Регулярное обновление ПО</li>
                <li>Резервное копирование данных</li>
            </ul>
            """,
            lesson_type="text",
            order=1,
            xp_reward=10
        )
        db.add(lesson)
        db.flush()

        # ========== Create Quiz ==========
        quiz = Quiz(
            lesson_id=lesson.id,
            title="Тест: Основы кибербезопасности",
            description="Проверьте свои знания по основам информационной безопасности",
            time_limit_minutes=5,
            passing_score=60,
            xp_reward=50
        )
        db.add(quiz)
        db.flush()

        # Question 1
        q1 = Question(
            quiz_id=quiz.id,
            text="Что такое фишинг?",
            question_type="single",
            order=1,
            points=10,
            explanation="Фишинг — это вид интернет-мошенничества, целью которого является получение конфиденциальных данных пользователей путём обмана."
        )
        db.add(q1)
        db.flush()

        for text, correct in [
            ("Попытка получить данные путём обмана", True),
            ("Тип компьютерного вируса", False),
            ("Метод шифрования данных", False),
            ("Протокол передачи файлов", False),
        ]:
            db.add(Answer(question_id=q1.id, text=text, is_correct=correct))

        # Question 2
        q2 = Question(
            quiz_id=quiz.id,
            text="Что означает аббревиатура DDoS?",
            question_type="single",
            order=2,
            points=10,
            explanation="DDoS (Distributed Denial of Service) — распределённая атака на отказ в обслуживании, когда множество компьютеров атакуют сервер."
        )
        db.add(q2)
        db.flush()

        for text, correct in [
            ("Distributed Denial of Service", True),
            ("Data Distribution Operating System", False),
            ("Digital Defense of Security", False),
            ("Dynamic Domain of Service", False),
        ]:
            db.add(Answer(question_id=q2.id, text=text, is_correct=correct))

        # Question 3
        q3 = Question(
            quiz_id=quiz.id,
            text="Какой метод защиты добавляет второй уровень проверки при входе?",
            question_type="single",
            order=3,
            points=10,
            explanation="Двухфакторная аутентификация (2FA) требует два разных способа подтверждения личности."
        )
        db.add(q3)
        db.flush()

        for text, correct in [
            ("Антивирус", False),
            ("Двухфакторная аутентификация (2FA)", True),
            ("Файервол", False),
            ("VPN", False),
        ]:
            db.add(Answer(question_id=q3.id, text=text, is_correct=correct))

        # Question 4
        q4 = Question(
            quiz_id=quiz.id,
            text="Что из перечисленного НЕ является вредоносным ПО?",
            question_type="single",
            order=4,
            points=10,
            explanation="Файервол — это средство защиты, а не вредоносное ПО. Вирусы, трояны и шифровальщики — это типы малвари."
        )
        db.add(q4)
        db.flush()

        for text, correct in [
            ("Вирус", False),
            ("Троян", False),
            ("Файервол", True),
            ("Шифровальщик (Ransomware)", False),
        ]:
            db.add(Answer(question_id=q4.id, text=text, is_correct=correct))

        # Question 5
        q5 = Question(
            quiz_id=quiz.id,
            text="Какой пароль наиболее безопасен?",
            question_type="single",
            order=5,
            points=10,
            explanation="Безопасный пароль должен быть длинным и содержать буквы разного регистра, цифры и специальные символы."
        )
        db.add(q5)
        db.flush()

        for text, correct in [
            ("password123", False),
            ("qwerty", False),
            ("Kj#9xL@2mNp!", True),
            ("123456789", False),
        ]:
            db.add(Answer(question_id=q5.id, text=text, is_correct=correct))

        # ========== Module 2: Сетевая безопасность ==========
        module2 = Module(
            course_id=course.id,
            title="Сетевая безопасность",
            description="Защита сетей и данных при передаче",
            order=2
        )
        db.add(module2)
        db.flush()

        lesson2 = Lesson(
            module_id=module2.id,
            title="Основы сетевой безопасности",
            content="""
            <h2>Сетевая безопасность</h2>
            <p>Сетевая безопасность — это комплекс мер по защите сетевой инфраструктуры.</p>

            <h3>Ключевые понятия:</h3>
            <ul>
                <li><strong>Файервол (Firewall)</strong> — фильтрует входящий и исходящий трафик</li>
                <li><strong>VPN</strong> — создаёт зашифрованный туннель для безопасной передачи данных</li>
                <li><strong>IDS/IPS</strong> — системы обнаружения и предотвращения вторжений</li>
                <li><strong>SSL/TLS</strong> — протоколы шифрования данных</li>
            </ul>

            <h3>Типы сетевых атак:</h3>
            <ul>
                <li>Man-in-the-Middle (MITM)</li>
                <li>ARP-spoofing</li>
                <li>DNS-spoofing</li>
                <li>Сниффинг трафика</li>
            </ul>
            """,
            lesson_type="text",
            order=1,
            xp_reward=10
        )
        db.add(lesson2)
        db.flush()

        # Quiz 2
        quiz2 = Quiz(
            lesson_id=lesson2.id,
            title="Тест: Сетевая безопасность",
            description="Проверьте знания по сетевой безопасности",
            time_limit_minutes=5,
            passing_score=60,
            xp_reward=50
        )
        db.add(quiz2)
        db.flush()

        # Quiz 2 Questions
        q2_1 = Question(
            quiz_id=quiz2.id,
            text="Что такое VPN?",
            question_type="single",
            order=1,
            points=10,
            explanation="VPN (Virtual Private Network) создаёт зашифрованное соединение через публичную сеть."
        )
        db.add(q2_1)
        db.flush()

        for text, correct in [
            ("Виртуальная частная сеть", True),
            ("Вирусная программа", False),
            ("Тип файервола", False),
            ("Протокол электронной почты", False),
        ]:
            db.add(Answer(question_id=q2_1.id, text=text, is_correct=correct))

        q2_2 = Question(
            quiz_id=quiz2.id,
            text="Какой протокол используется для шифрования веб-трафика?",
            question_type="single",
            order=2,
            points=10,
            explanation="HTTPS использует SSL/TLS для шифрования данных между браузером и сервером."
        )
        db.add(q2_2)
        db.flush()

        for text, correct in [
            ("HTTP", False),
            ("FTP", False),
            ("HTTPS (SSL/TLS)", True),
            ("SMTP", False),
        ]:
            db.add(Answer(question_id=q2_2.id, text=text, is_correct=correct))

        q2_3 = Question(
            quiz_id=quiz2.id,
            text="Что делает файервол?",
            question_type="single",
            order=3,
            points=10,
            explanation="Файервол фильтрует сетевой трафик на основе заданных правил."
        )
        db.add(q2_3)
        db.flush()

        for text, correct in [
            ("Шифрует файлы", False),
            ("Фильтрует сетевой трафик", True),
            ("Сканирует на вирусы", False),
            ("Создаёт резервные копии", False),
        ]:
            db.add(Answer(question_id=q2_3.id, text=text, is_correct=correct))

        q2_4 = Question(
            quiz_id=quiz2.id,
            text="Что такое MITM-атака?",
            question_type="single",
            order=4,
            points=10,
            explanation="Man-in-the-Middle — атака, при которой злоумышленник перехватывает коммуникацию между двумя сторонами."
        )
        db.add(q2_4)
        db.flush()

        for text, correct in [
            ("Атака на пароли", False),
            ("Перехват данных между отправителем и получателем", True),
            ("Вирусная атака", False),
            ("Атака на базу данных", False),
        ]:
            db.add(Answer(question_id=q2_4.id, text=text, is_correct=correct))

        # ========== COURSE 2: Web Security ==========
        course2 = Course(
            title="Безопасность веб-приложений",
            description="Изучите уязвимости веб-приложений и методы их защиты. OWASP Top 10, XSS, SQL-инъекции.",
            difficulty="intermediate",
            category="web",
            xp_reward=150,
            duration_hours=4
        )
        db.add(course2)
        db.flush()

        # Module 1: OWASP Top 10
        c2_module1 = Module(
            course_id=course2.id,
            title="OWASP Top 10",
            description="Самые распространённые уязвимости веб-приложений",
            order=1
        )
        db.add(c2_module1)
        db.flush()

        c2_lesson1 = Lesson(
            module_id=c2_module1.id,
            title="Введение в OWASP",
            content="""
            <h2>OWASP Top 10</h2>
            <p>OWASP (Open Web Application Security Project) — международная организация,
            которая публикует список 10 самых критичных уязвимостей веб-приложений.</p>

            <h3>Top 10 уязвимостей (2021):</h3>
            <ol>
                <li><strong>Broken Access Control</strong> — нарушение контроля доступа</li>
                <li><strong>Cryptographic Failures</strong> — криптографические ошибки</li>
                <li><strong>Injection</strong> — инъекции (SQL, NoSQL, OS)</li>
                <li><strong>Insecure Design</strong> — небезопасный дизайн</li>
                <li><strong>Security Misconfiguration</strong> — неправильная конфигурация</li>
                <li><strong>Vulnerable Components</strong> — уязвимые компоненты</li>
                <li><strong>Auth Failures</strong> — ошибки аутентификации</li>
                <li><strong>Data Integrity Failures</strong> — нарушение целостности данных</li>
                <li><strong>Logging Failures</strong> — недостаточное логирование</li>
                <li><strong>SSRF</strong> — подделка запросов на стороне сервера</li>
            </ol>
            """,
            lesson_type="text",
            order=1,
            xp_reward=15
        )
        db.add(c2_lesson1)
        db.flush()

        c2_quiz1 = Quiz(
            lesson_id=c2_lesson1.id,
            title="Тест: OWASP Top 10",
            description="Проверьте знания об основных уязвимостях веб-приложений",
            time_limit_minutes=5,
            passing_score=60,
            xp_reward=60
        )
        db.add(c2_quiz1)
        db.flush()

        # Questions for OWASP quiz
        c2_q1 = Question(
            quiz_id=c2_quiz1.id,
            text="Что такое OWASP?",
            question_type="single",
            order=1,
            points=10,
            explanation="OWASP — это открытый проект по безопасности веб-приложений."
        )
        db.add(c2_q1)
        db.flush()
        for text, correct in [
            ("Проект по безопасности веб-приложений", True),
            ("Язык программирования", False),
            ("Тип базы данных", False),
            ("Протокол шифрования", False),
        ]:
            db.add(Answer(question_id=c2_q1.id, text=text, is_correct=correct))

        c2_q2 = Question(
            quiz_id=c2_quiz1.id,
            text="Какая уязвимость на 1 месте в OWASP Top 10 (2021)?",
            question_type="single",
            order=2,
            points=10,
            explanation="Broken Access Control занимает первое место в списке OWASP Top 10 2021."
        )
        db.add(c2_q2)
        db.flush()
        for text, correct in [
            ("SQL Injection", False),
            ("Broken Access Control", True),
            ("XSS", False),
            ("CSRF", False),
        ]:
            db.add(Answer(question_id=c2_q2.id, text=text, is_correct=correct))

        c2_q3 = Question(
            quiz_id=c2_quiz1.id,
            text="Что такое Injection-атака?",
            question_type="single",
            order=3,
            points=10,
            explanation="Injection — внедрение вредоносного кода в запросы к приложению."
        )
        db.add(c2_q3)
        db.flush()
        for text, correct in [
            ("Внедрение вредоносного кода в запросы", True),
            ("Перехват сетевого трафика", False),
            ("Подбор пароля", False),
            ("Отказ в обслуживании", False),
        ]:
            db.add(Answer(question_id=c2_q3.id, text=text, is_correct=correct))

        # Module 2: XSS
        c2_module2 = Module(
            course_id=course2.id,
            title="Cross-Site Scripting (XSS)",
            description="Изучите XSS-атаки и методы защиты",
            order=2
        )
        db.add(c2_module2)
        db.flush()

        c2_lesson2 = Lesson(
            module_id=c2_module2.id,
            title="Типы XSS-атак",
            content="""
            <h2>Cross-Site Scripting (XSS)</h2>
            <p>XSS — атака, при которой злоумышленник внедряет вредоносный скрипт на веб-страницу.</p>

            <h3>Типы XSS:</h3>
            <ul>
                <li><strong>Stored XSS</strong> — скрипт сохраняется на сервере (в БД)</li>
                <li><strong>Reflected XSS</strong> — скрипт отражается от сервера в ответе</li>
                <li><strong>DOM-based XSS</strong> — скрипт выполняется в DOM браузера</li>
            </ul>

            <h3>Защита от XSS:</h3>
            <ul>
                <li>Экранирование вывода (HTML encoding)</li>
                <li>Content Security Policy (CSP)</li>
                <li>HttpOnly cookies</li>
                <li>Валидация входных данных</li>
            </ul>
            """,
            lesson_type="text",
            order=1,
            xp_reward=15
        )
        db.add(c2_lesson2)
        db.flush()

        c2_quiz2 = Quiz(
            lesson_id=c2_lesson2.id,
            title="Тест: XSS-атаки",
            description="Проверьте знания о Cross-Site Scripting",
            time_limit_minutes=5,
            passing_score=60,
            xp_reward=60
        )
        db.add(c2_quiz2)
        db.flush()

        c2_q4 = Question(
            quiz_id=c2_quiz2.id,
            text="Какой тип XSS сохраняется в базе данных?",
            question_type="single",
            order=1,
            points=10,
            explanation="Stored XSS сохраняется на сервере и выполняется при каждом просмотре страницы."
        )
        db.add(c2_q4)
        db.flush()
        for text, correct in [
            ("Reflected XSS", False),
            ("Stored XSS", True),
            ("DOM-based XSS", False),
            ("Blind XSS", False),
        ]:
            db.add(Answer(question_id=c2_q4.id, text=text, is_correct=correct))

        c2_q5 = Question(
            quiz_id=c2_quiz2.id,
            text="Что такое CSP?",
            question_type="single",
            order=2,
            points=10,
            explanation="Content Security Policy — HTTP-заголовок для защиты от XSS и других атак."
        )
        db.add(c2_q5)
        db.flush()
        for text, correct in [
            ("Content Security Policy", True),
            ("Cross-Site Protection", False),
            ("Cookie Security Protocol", False),
            ("Client Side Processing", False),
        ]:
            db.add(Answer(question_id=c2_q5.id, text=text, is_correct=correct))

        c2_q6 = Question(
            quiz_id=c2_quiz2.id,
            text="Какой флаг cookie защищает от доступа через JavaScript?",
            question_type="single",
            order=3,
            points=10,
            explanation="HttpOnly запрещает доступ к cookie через JavaScript."
        )
        db.add(c2_q6)
        db.flush()
        for text, correct in [
            ("Secure", False),
            ("SameSite", False),
            ("HttpOnly", True),
            ("Path", False),
        ]:
            db.add(Answer(question_id=c2_q6.id, text=text, is_correct=correct))

        # ========== COURSE 3: Cryptography ==========
        course3 = Course(
            title="Основы криптографии",
            description="Изучите принципы шифрования, хеширования и цифровых подписей.",
            difficulty="advanced",
            category="crypto",
            xp_reward=200,
            duration_hours=6
        )
        db.add(course3)
        db.flush()

        c3_module1 = Module(
            course_id=course3.id,
            title="Симметричное шифрование",
            description="AES, DES и другие симметричные алгоритмы",
            order=1
        )
        db.add(c3_module1)
        db.flush()

        c3_lesson1 = Lesson(
            module_id=c3_module1.id,
            title="Симметричные алгоритмы",
            content="""
            <h2>Симметричное шифрование</h2>
            <p>В симметричном шифровании один ключ используется для шифрования и расшифрования.</p>

            <h3>Популярные алгоритмы:</h3>
            <ul>
                <li><strong>AES</strong> — Advanced Encryption Standard (128/192/256 бит)</li>
                <li><strong>DES</strong> — Data Encryption Standard (устарел, 56 бит)</li>
                <li><strong>3DES</strong> — Triple DES (168 бит)</li>
                <li><strong>ChaCha20</strong> — современный потоковый шифр</li>
            </ul>

            <h3>Режимы шифрования:</h3>
            <ul>
                <li>ECB — Electronic Codebook (небезопасен)</li>
                <li>CBC — Cipher Block Chaining</li>
                <li>GCM — Galois/Counter Mode (с аутентификацией)</li>
            </ul>
            """,
            lesson_type="text",
            order=1,
            xp_reward=20
        )
        db.add(c3_lesson1)
        db.flush()

        c3_quiz1 = Quiz(
            lesson_id=c3_lesson1.id,
            title="Тест: Симметричное шифрование",
            description="Проверьте знания о симметричных алгоритмах",
            time_limit_minutes=5,
            passing_score=60,
            xp_reward=70
        )
        db.add(c3_quiz1)
        db.flush()

        c3_q1 = Question(
            quiz_id=c3_quiz1.id,
            text="Какой алгоритм является стандартом симметричного шифрования?",
            question_type="single",
            order=1,
            points=10,
            explanation="AES (Advanced Encryption Standard) — современный стандарт симметричного шифрования."
        )
        db.add(c3_q1)
        db.flush()
        for text, correct in [
            ("RSA", False),
            ("AES", True),
            ("SHA-256", False),
            ("MD5", False),
        ]:
            db.add(Answer(question_id=c3_q1.id, text=text, is_correct=correct))

        c3_q2 = Question(
            quiz_id=c3_quiz1.id,
            text="Какой режим шифрования считается небезопасным?",
            question_type="single",
            order=2,
            points=10,
            explanation="ECB шифрует одинаковые блоки одинаково, что раскрывает паттерны в данных."
        )
        db.add(c3_q2)
        db.flush()
        for text, correct in [
            ("CBC", False),
            ("GCM", False),
            ("ECB", True),
            ("CTR", False),
        ]:
            db.add(Answer(question_id=c3_q2.id, text=text, is_correct=correct))

        c3_q3 = Question(
            quiz_id=c3_quiz1.id,
            text="Сколько бит в ключе AES-256?",
            question_type="single",
            order=3,
            points=10,
            explanation="AES-256 использует ключ длиной 256 бит."
        )
        db.add(c3_q3)
        db.flush()
        for text, correct in [
            ("128", False),
            ("192", False),
            ("256", True),
            ("512", False),
        ]:
            db.add(Answer(question_id=c3_q3.id, text=text, is_correct=correct))

        # Module 2: Hashing
        c3_module2 = Module(
            course_id=course3.id,
            title="Хеширование",
            description="SHA, MD5 и хранение паролей",
            order=2
        )
        db.add(c3_module2)
        db.flush()

        c3_lesson2 = Lesson(
            module_id=c3_module2.id,
            title="Хеш-функции",
            content="""
            <h2>Хеширование</h2>
            <p>Хеш-функция преобразует данные произвольной длины в строку фиксированной длины.</p>

            <h3>Свойства хеш-функций:</h3>
            <ul>
                <li>Детерминированность — одинаковый вход = одинаковый выход</li>
                <li>Необратимость — невозможно восстановить исходные данные</li>
                <li>Устойчивость к коллизиям — сложно найти два разных входа с одинаковым хешем</li>
            </ul>

            <h3>Алгоритмы:</h3>
            <ul>
                <li><strong>MD5</strong> — 128 бит (устарел, небезопасен)</li>
                <li><strong>SHA-1</strong> — 160 бит (устарел)</li>
                <li><strong>SHA-256</strong> — 256 бит (рекомендуется)</li>
                <li><strong>bcrypt/scrypt/Argon2</strong> — для паролей</li>
            </ul>
            """,
            lesson_type="text",
            order=1,
            xp_reward=20
        )
        db.add(c3_lesson2)
        db.flush()

        c3_quiz2 = Quiz(
            lesson_id=c3_lesson2.id,
            title="Тест: Хеширование",
            description="Проверьте знания о хеш-функциях",
            time_limit_minutes=5,
            passing_score=60,
            xp_reward=70
        )
        db.add(c3_quiz2)
        db.flush()

        c3_q4 = Question(
            quiz_id=c3_quiz2.id,
            text="Какой алгоритм рекомендуется для хеширования паролей?",
            question_type="single",
            order=1,
            points=10,
            explanation="bcrypt, scrypt и Argon2 специально разработаны для хеширования паролей."
        )
        db.add(c3_q4)
        db.flush()
        for text, correct in [
            ("MD5", False),
            ("SHA-256", False),
            ("bcrypt", True),
            ("Base64", False),
        ]:
            db.add(Answer(question_id=c3_q4.id, text=text, is_correct=correct))

        c3_q5 = Question(
            quiz_id=c3_quiz2.id,
            text="Почему MD5 считается небезопасным?",
            question_type="single",
            order=2,
            points=10,
            explanation="Для MD5 найдены практические коллизии — разные данные с одинаковым хешем."
        )
        db.add(c3_q5)
        db.flush()
        for text, correct in [
            ("Слишком медленный", False),
            ("Найдены коллизии", True),
            ("Слишком длинный хеш", False),
            ("Требует много памяти", False),
        ]:
            db.add(Answer(question_id=c3_q5.id, text=text, is_correct=correct))

        c3_q6 = Question(
            quiz_id=c3_quiz2.id,
            text="Какова длина хеша SHA-256?",
            question_type="single",
            order=3,
            points=10,
            explanation="SHA-256 создаёт хеш длиной 256 бит (32 байта, 64 hex-символа)."
        )
        db.add(c3_q6)
        db.flush()
        for text, correct in [
            ("128 бит", False),
            ("160 бит", False),
            ("256 бит", True),
            ("512 бит", False),
        ]:
            db.add(Answer(question_id=c3_q6.id, text=text, is_correct=correct))

        db.commit()
        print("✅ База данных готова!")
        print("📚 Создано 3 курса:")
        print("   - Основы кибербезопасности (beginner, 2 модуля)")
        print("   - Безопасность веб-приложений (intermediate, 2 модуля)")
        print("   - Основы криптографии (advanced, 2 модуля)")
        print("🏆 Создано 3 достижения")
        print("\n🌐 Откройте http://localhost:8000 и зарегистрируйтесь!")

    except Exception as e:
        db.rollback()
        print(f"❌ Ошибка: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
