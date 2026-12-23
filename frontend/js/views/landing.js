// Public Landing Page — Premium Modern EdTech Showcase
import { apiFetch } from '../api.js';
import { escapeHtml, icon } from '../ui.js';

export async function renderLanding(container, { toggleTheme, theme }) {
  let stats = { subjects: 6, materials: 18, quizzes: 6, questions: 30, students: 4 };
  try {
    stats = await apiFetch('/api/public/stats', { auth: false });
  } catch { /* use defaults */ }

  container.innerHTML = `
    <div style="min-height:100vh;display:flex;flex-direction:column">
      <header class="landing-nav">
        <div class="landing-nav-inner">
          <a href="#/" class="row" style="color:var(--text)">
            <div class="brand-mark">${icon('logo', 21)}</div>
            <div>
              <div class="brand-name">Study<span>AI</span></div>
            </div>
          </a>
          <div class="row">
            <button class="icon-btn" id="landing-theme-btn" title="Toggle theme">${icon(theme === 'dark' ? 'sun' : 'moon', 17)}</button>
            <a href="#/login" class="btn btn-ghost">Sign In</a>
            <a href="#/register" class="btn btn-primary">Get Started Free</a>
          </div>
        </div>
      </header>

      <section class="landing-hero">
        <div class="landing-hero-inner">
          <div>
            <div class="hero-badge">${icon('sparkles', 14)} Adaptive AI Learning &amp; Assessment Platform</div>
            <h1 class="hero-title">Learn smarter with <span class="grad">personalized AI</span> guidance.</h1>
            <p class="hero-subtitle">
              StudyAI combines structured subject-wise lessons, timed assessments, real-time weak-topic detection,
              and an instant AI doubt solver — all tailored to your exact pace and goals.
            </p>
            <div class="row-wrap">
              <a href="#/register" class="btn btn-primary btn-lg">Start Learning Free ${icon('arrowRight', 18)}</a>
              <a href="#/login" class="btn btn-secondary btn-lg">Try Demo Account</a>
            </div>
            <div class="row-wrap" style="margin-top:20px;font-size:0.82rem;color:var(--text-muted)">
              <span>✓ Adaptive study paths</span>
              <span>✓ Instant quiz grading</span>
              <span>✓ Built-in AI Tutor</span>
              <span>✓ Admin analytics</span>
            </div>
          </div>

          <div class="hero-preview stack-md">
            <div class="row-between">
              <div>
                <div style="font-size:0.75rem;color:var(--text-muted);font-weight:700;text-transform:uppercase;letter-spacing:0.06em">Live Study Snapshot</div>
                <h3 style="font-size:1.1rem;margin-top:2px">Personalized Next Steps</h3>
              </div>
              <span class="badge badge-success">● Active Streak: 7d</span>
            </div>

            <div class="rec-item" style="background:var(--primary-soft);border-color:var(--primary-border)">
              <div>
                <span class="badge badge-primary">High Priority</span>
                <div style="font-weight:700;margin-top:6px">Chain Rule &amp; Composite Functions</div>
                <div style="font-size:0.8rem;color:var(--text-secondary)">Recommended after 40% Calculus quiz check</div>
              </div>
              <span style="font-size:0.78rem;font-weight:700;color:var(--primary)">16 min</span>
            </div>

            <div class="rec-item">
              <div>
                <span class="badge badge-warning">AI Coach</span>
                <div style="font-weight:700;margin-top:6px">Ask Tutor: Eigenvalues Intuition</div>
                <div style="font-size:0.8rem;color:var(--text-secondary)">Worked examples &amp; step-by-step check</div>
              </div>
              <span style="font-size:0.78rem;font-weight:700;color:var(--text-muted)">5 min</span>
            </div>

            <div class="stack-sm">
              <div class="row-between" style="font-size:0.82rem;font-weight:600">
                <span>Algorithms &amp; Big-O Mastery</span>
                <span style="color:var(--success)">100%</span>
              </div>
              <div class="progress-track"><div class="progress-fill" style="width:100%;background:var(--success)"></div></div>
              <div class="row-between" style="font-size:0.82rem;font-weight:600;margin-top:4px">
                <span>Python &amp; SQL Fundamentals</span>
                <span style="color:var(--primary)">88%</span>
              </div>
              <div class="progress-track"><div class="progress-fill" style="width:88%"></div></div>
            </div>
          </div>
        </div>
      </section>

      <div class="hero-stats-strip">
        <div class="card kpi-card">
          <div class="kpi-label">Core Subjects</div>
          <div class="kpi-value">${escapeHtml(stats.subjects)}</div>
          <div class="kpi-sub">STEM &amp; AI curriculum</div>
        </div>
        <div class="card kpi-card">
          <div class="kpi-label">Structured Lessons</div>
          <div class="kpi-value">${escapeHtml(stats.materials)}</div>
          <div class="kpi-sub">Markdown notes &amp; examples</div>
        </div>
        <div class="card kpi-card">
          <div class="kpi-label">Practice Quizzes</div>
          <div class="kpi-value">${escapeHtml(stats.quizzes)}</div>
          <div class="kpi-sub">${escapeHtml(stats.questions)} graded questions</div>
        </div>
        <div class="card kpi-card">
          <div class="kpi-label">AI Doubt Solver</div>
          <div class="kpi-value">24/7</div>
          <div class="kpi-sub">Instant step-by-step help</div>
        </div>
      </div>

      <section class="landing-section">
        <div style="text-align:center;max-width:620px;margin:0 auto 36px">
          <h2 style="font-size:1.95rem;font-weight:800">Everything you need to master every subject</h2>
          <p style="color:var(--text-secondary);margin-top:8px">Built as a complete full-stack platform with SQLite persistence, adaptive analytics, and role-based dashboards.</p>
        </div>
        <div class="grid-3">
          ${[
            ['sparkles', '#6366f1', 'AI-Powered Doubt Solving', 'Ask conceptual questions or math expressions anytime. Get structured step-by-step explanations grounded in course lessons.'],
            ['target', '#8b5cf6', 'Personalized Recommendations', 'Our engine tracks quiz accuracy and topic tags to automatically surface weak-area remediation and next best lessons.'],
            ['quiz', '#10b981', 'Timed Online Assessments', 'Take subject quizzes with live countdown timers, instant auto-grading, detailed answer reviews, and XP rewards.'],
            ['chart', '#06b6d4', 'Progress & Mastery Analytics', 'Monitor score trends over time, subject mastery rings, topic-level accuracy, and exportable study reports.'],
            ['book', '#f59e0b', 'Subject-Wise Library', 'Read curated lessons with code snippets, formulas, key takeaways, search & filters, bookmarking, and completion tracking.'],
            ['shield', '#f43f5e', 'Full Admin Dashboard', 'Manage students, create subjects, publish new lessons, author quizzes & questions, and monitor platform-wide engagement.'],
          ].map(([ic, col, title, desc]) => `
            <div class="card card-hover stack-sm">
              <div class="kpi-icon" style="background:${col}1f;color:${col}">${icon(ic, 19)}</div>
              <h3 style="font-size:1.05rem">${title}</h3>
              <p style="font-size:0.88rem;color:var(--text-secondary)">${desc}</p>
            </div>
          `).join('')}
        </div>
      </section>

      <footer class="landing-footer">
        <strong>StudyAI</strong> — Personalized Learning &amp; Assessment Platform · Built with Python, SQLite &amp; Modern Web Standards
      </footer>
    </div>
  `;

  container.querySelector('#landing-theme-btn').onclick = () => {
    toggleTheme();
    renderLanding(container, { toggleTheme, theme: document.documentElement.dataset.theme });
  };
}
