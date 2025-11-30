// ========== Global State ==========
const API_BASE = '';

// ========== Auth Helpers ==========
function getToken() {
    return localStorage.getItem('token');
}

function getUser() {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

function isLoggedIn() {
    return !!getToken();
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/';
}

// ========== API Helpers ==========
async function fetchWithAuth(url, options = {}) {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    return fetch(API_BASE + url, {
        ...options,
        headers
    });
}

// ========== Toast Notifications ==========
function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// ========== Navigation ==========
function updateNavigation() {
    const navAuth = document.getElementById('navAuth');
    if (!navAuth) return;

    if (isLoggedIn()) {
        const user = getUser();
        const adminLink = user?.role === 'admin' ? '<a href="/admin" class="nav-link admin-link">Админ</a>' : '';
        navAuth.innerHTML = `
            ${adminLink}
            <a href="/dashboard" class="nav-link">
                <span class="user-avatar-small">👤</span>
                <span>${user?.username || 'Профиль'}</span>
            </a>
            <button class="btn btn-secondary" onclick="logout()">Выйти</button>
        `;

        // Update hero buttons if on home page
        const heroStartBtn = document.getElementById('heroStartBtn');
        if (heroStartBtn) {
            heroStartBtn.href = '/dashboard';
            heroStartBtn.textContent = 'Личный кабинет';
        }

        const ctaRegisterBtn = document.getElementById('ctaRegisterBtn');
        if (ctaRegisterBtn) {
            ctaRegisterBtn.href = '/courses';
            ctaRegisterBtn.textContent = 'Смотреть курсы';
        }
    } else {
        navAuth.innerHTML = `
            <a href="/login" class="btn btn-secondary">Войти</a>
            <a href="/register" class="btn btn-primary">Регистрация</a>
        `;
    }
}

// ========== Mobile Navigation ==========
function initMobileNav() {
    const toggle = document.getElementById('navToggle');
    const links = document.getElementById('navLinks');

    if (toggle && links) {
        toggle.addEventListener('click', () => {
            links.classList.toggle('active');
        });
    }
}

// ========== Category Navigation ==========
function initCategoryCards() {
    const categoryCards = document.querySelectorAll('.category-card');
    categoryCards.forEach(card => {
        card.addEventListener('click', () => {
            const category = card.dataset.category;
            window.location.href = `/courses?category=${category}`;
        });
    });
}

// ========== Initialize ==========
document.addEventListener('DOMContentLoaded', () => {
    updateNavigation();
    initMobileNav();
    initCategoryCards();
});

// ========== Utility Functions ==========
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('ru-RU', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function formatNumber(num) {
    return num.toLocaleString('ru-RU');
}

// ========== XP & Level Calculations ==========
function calculateLevel(xp) {
    let level = 1;
    let xpNeeded = 0;
    let increment = 100;

    while (xp >= xpNeeded) {
        level++;
        xpNeeded += increment;
        increment += 50;
    }

    return level - 1;
}

function xpForNextLevel(currentLevel) {
    let xpNeeded = 0;
    let increment = 100;

    for (let i = 0; i < currentLevel; i++) {
        xpNeeded += increment;
        increment += 50;
    }

    return xpNeeded;
}

// ========== Debounce ==========
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}
