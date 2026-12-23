// StudyAI SPA Bootstrapper, Theme Manager & Hash Router
import { apiFetch, clearAuth, getCachedUser, getToken, updateCachedUser } from './api.js';
import { escapeHtml, icon, initials, toast } from './ui.js';
import { renderLanding } from './views/landing.js';
import { renderAuth } from './views/auth.js';
import { renderDashboard } from './views/dashboard.js';
import { renderMaterialReader, renderMaterials } from './views/materials.js';
import { renderQuizRunner, renderQuizzes } from './views/quizzes.js';
import { renderTutor } from './views/tutor.js';
import { renderProgress } from './views/progress.js';
import { renderProfile } from './views/profile.js';
import { renderAdmin } from './views/admin.js';

const THEME_KEY = 'studyai_theme';
let currentUser = getCachedUser();
let activeCleanup = null;

function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem(THEME_KEY, theme);
}

function toggleTheme() {
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  applyTheme(next);
  return next;
}

function parseRoute() {
  const raw = window.location.hash.replace(/^#/, '') || '/';
  const [pathPart, queryPart] = raw.split('?');
  const query = {};
  if (queryPart) {
    new URLSearchParams(queryPart).forEach((v, k) => { query[k] = v; });
  }
  return { path: pathPart || '/', query };
}

function updateUserChrome(user) {
  if (!user) return;
  currentUser = user;
  updateCachedUser(user);
  const xpPill = document.getElementById('chrome-xp');
  if (xpPill) xpPill.textContent = `${user.xp_points.toLocaleString()} XP`;
  const streakPill = document.getElementById('chrome-streak');
  if (streakPill) streakPill.textContent = `${user.streak_days}d`;
  const nameEl = document.getElementById('chrome-user-name');
  if (nameEl) nameEl.textContent = user.name;
  const avEl = document.getElementById('chrome-user-avatar');
  if (avEl) {
    avEl.style.background = user.avatar_color || '#6366f1';
    avEl.textContent = initials(user.name);
  }
}

function renderShell(activePath, pageTitle) {
  const app = document.getElementById('app');
  const isAdmin = currentUser?.role === 'admin';
  const navItems = [
    ['#/dashboard', 'home', 'Dashboard'],
    ['#/materials', 'book', 'Learning Materials'],
    ['#/quizzes', 'quiz', 'Quizzes & Tests'],
    ['#/tutor', 'sparkles', 'AI Doubt Solver'],
    ['#/progress', 'chart', 'Scores & Progress'],
  ];

  const isActive = (href) => {
    const target = href.slice(1);
    return activePath === target || activePath.startsWith(target + '/') || (target === '/quizzes' && activePath.startsWith('/quiz/'));
  };

  app.innerHTML = `
    <div class="app-shell">
      <div class="sidebar-backdrop" id="sidebar-backdrop"></div>
      <aside class="sidebar" id="app-sidebar">
        <a href="#/dashboard" class="sidebar-brand" style="color:var(--text)">
          <div class="brand-mark">${icon('logo', 21)}</div>
          <div>
            <div class="brand-name">Study<span>AI</span></div>
            <div class="brand-sub">Smart Learning</div>
          </div>
        </a>
        <nav class="sidebar-nav">
          <div class="nav-section-label">Learn</div>
          ${navItems.map(([href, ic, label]) => `
            <a href="${href}" class="nav-item ${isActive(href) ? 'active' : ''}">${icon(ic, 18)}<span>${label}</span></a>
          `).join('')}
          ${isAdmin ? `
            <div class="nav-section-label">Educator</div>
            <a href="#/admin" class="nav-item ${isActive('#/admin') ? 'active' : ''}">${icon('shield', 18)}<span>Admin Dashboard</span></a>
          ` : ''}
          <div class="nav-section-label">Account</div>
          <a href="#/profile" class="nav-item ${isActive('#/profile') ? 'active' : ''}">${icon('user', 18)}<span>Profile &amp; Goals</span></a>
        </nav>
        <div class="sidebar-footer">
          <div class="user-chip">
            <div class="avatar" id="chrome-user-avatar" style="background:${escapeHtml(currentUser.avatar_color || '#6366f1')}">${initials(currentUser.name)}</div>
            <div class="user-chip-info">
              <div class="user-chip-name" id="chrome-user-name">${escapeHtml(currentUser.name)}</div>
              <div class="user-chip-role">${escapeHtml(currentUser.role)}</div>
            </div>
          </div>
          <button class="btn btn-ghost btn-block" id="logout-btn" style="justify-content:flex-start;color:var(--danger)">
            ${icon('logout', 16)} Sign Out
          </button>
        </div>
      </aside>

      <div class="app-main">
        <header class="topbar">
          <div class="topbar-left">
            <button class="icon-btn mobile-menu-btn" id="mobile-menu-btn" aria-label="Menu">${icon('menu', 18)}</button>
            <div class="topbar-title">${escapeHtml(pageTitle)}</div>
          </div>
          <div class="topbar-right">
            <span class="pill-bar" title="Daily streak">🔥 <span id="chrome-streak">${currentUser.streak_days}d</span></span>
            <span class="pill-bar" style="color:var(--primary)" title="Total XP">⚡ <span id="chrome-xp">${(currentUser.xp_points || 0).toLocaleString()} XP</span></span>
            <button class="icon-btn" id="theme-toggle-btn" title="Toggle light/dark mode">${icon(document.documentElement.dataset.theme === 'dark' ? 'sun' : 'moon', 17)}</button>
          </div>
        </header>
        <main class="page-content" id="view-container"></main>
      </div>
    </div>
  `;

  const sidebar = document.getElementById('app-sidebar');
  const backdrop = document.getElementById('sidebar-backdrop');
  const closeDrawer = () => {
    sidebar.classList.remove('open');
    backdrop.classList.remove('open');
  };
  document.getElementById('mobile-menu-btn').onclick = () => {
    sidebar.classList.add('open');
    backdrop.classList.add('open');
  };
  backdrop.onclick = closeDrawer;
  sidebar.querySelectorAll('a').forEach(a => { a.onclick = closeDrawer; });

  document.getElementById('theme-toggle-btn').onclick = (e) => {
    const next = toggleTheme();
    e.currentTarget.innerHTML = icon(next === 'dark' ? 'sun' : 'moon', 17);
  };
  document.getElementById('logout-btn').onclick = () => {
    clearAuth();
    currentUser = null;
    toast('Signed out successfully', 'info');
    window.location.hash = '#/';
  };

  return document.getElementById('view-container');
}

async function route() {
  if (activeCleanup) {
    try { activeCleanup(); } catch { /* ignore */ }
    activeCleanup = null;
  }

  const { path, query } = parseRoute();
  const app = document.getElementById('app');
  const hasToken = Boolean(getToken() && currentUser);

  // Public routes
  if (path === '/' || path === '') {
    renderLanding(app, { toggleTheme, theme: document.documentElement.dataset.theme });
    return;
  }
  if (path === '/login' || path === '/register') {
    if (hasToken) {
      window.location.hash = currentUser.role === 'admin' ? '#/admin' : '#/dashboard';
      return;
    }
    renderAuth(app, {
      mode: path === '/register' ? 'register' : 'login',
      onSuccess: (user) => {
        currentUser = user;
        window.location.hash = user.role === 'admin' ? '#/admin' : '#/dashboard';
      },
    });
    return;
  }

  // Protected routes
  if (!hasToken) {
    window.location.hash = '#/login';
    return;
  }

  const onXpUpdate = (xp) => {
    if (!currentUser) return;
    currentUser.xp_points = xp;
    updateUserChrome(currentUser);
  };

  if (path === '/dashboard') {
    const vc = renderShell(path, 'Student Dashboard');
    await renderDashboard(vc, { onUserUpdate: updateUserChrome });
  } else if (path === '/materials') {
    const vc = renderShell(path, 'Learning Materials');
    await renderMaterials(vc, { query, onXpUpdate });
  } else if (/^\/materials\/\d+$/.test(path)) {
    const id = Number(path.split('/')[2]);
    const vc = renderShell('/materials', 'Lesson Reader');
    await renderMaterialReader(vc, { id, onXpUpdate });
  } else if (path === '/quizzes') {
    const vc = renderShell(path, 'Quizzes & Assessments');
    await renderQuizzes(vc);
  } else if (/^\/quiz\/\d+$/.test(path)) {
    const id = Number(path.split('/')[2]);
    const vc = renderShell('/quizzes', 'Assessment Runner');
    await renderQuizRunner(vc, { id, onXpUpdate, registerCleanup: (fn) => { activeCleanup = fn; } });
  } else if (path === '/tutor') {
    const vc = renderShell(path, 'AI Doubt Solver');
    await renderTutor(vc, { onXpUpdate });
  } else if (path === '/progress') {
    const vc = renderShell(path, 'Scores & Progress');
    await renderProgress(vc);
  } else if (path === '/profile') {
    const vc = renderShell(path, 'Profile & Goals');
    await renderProfile(vc, { user: currentUser, onUserUpdate: updateUserChrome });
  } else if (path === '/admin') {
    if (currentUser.role !== 'admin') {
      toast('Admin access required', 'error');
      window.location.hash = '#/dashboard';
      return;
    }
    const vc = renderShell(path, 'Admin Dashboard');
    await renderAdmin(vc);
  } else {
    window.location.hash = '#/dashboard';
  }
}

async function init() {
  applyTheme(localStorage.getItem(THEME_KEY) || 'light');
  if (getToken()) {
    try {
      const me = await apiFetch('/api/auth/me');
      currentUser = me.user;
      updateCachedUser(me.user);
    } catch {
      clearAuth();
      currentUser = null;
    }
  }
  window.addEventListener('hashchange', route);
  route();
}

init();
