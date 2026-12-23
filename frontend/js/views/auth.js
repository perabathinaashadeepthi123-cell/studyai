// Student Login & Registration View with Demo Quick-Fill
import { apiFetch, setAuth } from '../api.js';
import { icon, toast } from '../ui.js';

export function renderAuth(container, { mode = 'login', onSuccess }) {
  const isRegister = mode === 'register';

  container.innerHTML = `
    <div class="auth-page">
      <div class="auth-aside">
        <a href="#/" class="row" style="color:#fff">
          <div class="brand-mark" style="background:rgba(255,255,255,0.2);box-shadow:none">${icon('logo', 22)}</div>
          <div class="brand-name" style="color:#fff">Study<span style="color:#e9d5ff;-webkit-background-clip:initial">AI</span></div>
        </a>
        <div class="stack-md" style="max-width:420px;position:relative;z-index:1">
          <h2 style="font-size:2.1rem;font-weight:800;color:#fff;line-height:1.15">
            Your personal AI study companion, built for real mastery.
          </h2>
          <p style="color:rgba(255,255,255,0.86);font-size:1rem;line-height:1.6">
            Track every quiz score, pinpoint weak topics automatically, ask doubts 24/7, and follow a dynamic curriculum tailored to your goals.
          </p>
          <div class="stack-sm" style="margin-top:8px;font-size:0.9rem;color:rgba(255,255,255,0.92)">
            <div>✦ 6 core subjects with rich lessons &amp; quizzes</div>
            <div>✦ Hybrid AI Tutor with step-by-step explanations</div>
            <div>✦ Complete student &amp; educator admin portals</div>
          </div>
        </div>
        <div style="font-size:0.82rem;color:rgba(255,255,255,0.72)">© 2026 StudyAI Platform</div>
      </div>

      <div class="auth-main">
        <div class="auth-card">
          <div class="row-between" style="margin-bottom:20px">
            <div>
              <h1 style="font-size:1.5rem;font-weight:800">${isRegister ? 'Create your account' : 'Welcome back'}</h1>
              <p style="font-size:0.88rem;color:var(--text-muted);margin-top:4px">
                ${isRegister ? 'Start your personalized learning journey today.' : 'Sign in to continue your StudyAI progress.'}
              </p>
            </div>
            <a href="#/" class="btn btn-ghost btn-sm">Home</a>
          </div>

          <form id="auth-form" class="stack-md">
            ${isRegister ? `
              <div class="field">
                <label for="auth-name">Full Name</label>
                <input class="input" id="auth-name" type="text" placeholder="e.g. Aarav Mehta" required minlength="2" />
              </div>
            ` : ''}
            <div class="field">
              <label for="auth-email">Email Address</label>
              <input class="input" id="auth-email" type="email" placeholder="you@university.edu" required />
            </div>
            <div class="field">
              <label for="auth-password">Password</label>
              <input class="input" id="auth-password" type="password" placeholder="${isRegister ? 'At least 6 characters' : 'Enter your password'}" required minlength="6" />
            </div>
            ${isRegister ? `
              <div class="grid-2" style="gap:12px">
                <div class="field">
                  <label for="auth-grade">Level / Program</label>
                  <select class="select" id="auth-grade">
                    <option>High School</option>
                    <option selected>Undergraduate</option>
                    <option>Graduate / Masters</option>
                    <option>Self-Learner</option>
                  </select>
                </div>
                <div class="field">
                  <label for="auth-goal">Primary Goal</label>
                  <input class="input" id="auth-goal" type="text" placeholder="e.g. Ace finals" />
                </div>
              </div>
            ` : ''}

            <div id="auth-error" style="display:none;padding:10px 12px;border-radius:10px;background:var(--danger-soft);color:var(--danger);font-size:0.84rem;font-weight:600"></div>

            <button type="submit" class="btn btn-primary btn-lg btn-block" id="auth-submit-btn">
              ${isRegister ? 'Create Student Account' : 'Sign In'} ${icon('arrowRight', 17)}
            </button>
          </form>

          ${!isRegister ? `
            <div style="margin-top:20px;padding-top:18px;border-top:1px solid var(--border)">
              <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:var(--text-muted);margin-bottom:10px">Quick Demo Login</div>
              <div class="grid-2" style="gap:10px">
                <button type="button" class="btn btn-secondary btn-sm" id="demo-student-btn">${icon('user', 14)} Demo Student</button>
                <button type="button" class="btn btn-secondary btn-sm" id="demo-admin-btn">${icon('shield', 14)} Demo Admin</button>
              </div>
              <div style="font-size:0.74rem;color:var(--text-muted);margin-top:8px;text-align:center">
                Student: <code>student@studyai.edu</code> · Admin: <code>admin@studyai.edu</code>
              </div>
            </div>
          ` : ''}

          <div style="text-align:center;margin-top:20px;font-size:0.88rem;color:var(--text-secondary)">
            ${isRegister
              ? `Already have an account? <a href="#/login" style="font-weight:700">Sign in</a>`
              : `New to StudyAI? <a href="#/register" style="font-weight:700">Create a free account</a>`}
          </div>
        </div>
      </div>
    </div>
  `;

  const errBox = container.querySelector('#auth-error');
  const submitBtn = container.querySelector('#auth-submit-btn');

  if (!isRegister) {
    container.querySelector('#demo-student-btn').onclick = () => {
      container.querySelector('#auth-email').value = 'student@studyai.edu';
      container.querySelector('#auth-password').value = 'Student@123';
      container.querySelector('#auth-form').requestSubmit();
    };
    container.querySelector('#demo-admin-btn').onclick = () => {
      container.querySelector('#auth-email').value = 'admin@studyai.edu';
      container.querySelector('#auth-password').value = 'Admin@123';
      container.querySelector('#auth-form').requestSubmit();
    };
  }

  container.querySelector('#auth-form').onsubmit = async (e) => {
    e.preventDefault();
    errBox.style.display = 'none';
    submitBtn.disabled = true;
    const origText = submitBtn.innerHTML;
    submitBtn.textContent = isRegister ? 'Creating account...' : 'Signing in...';

    try {
      const payload = {
        email: container.querySelector('#auth-email').value.trim(),
        password: container.querySelector('#auth-password').value,
      };
      if (isRegister) {
        payload.name = container.querySelector('#auth-name').value.trim();
        payload.grade_level = container.querySelector('#auth-grade').value;
        payload.learning_goal = container.querySelector('#auth-goal').value.trim() || 'Master core subjects & ace assessments';
      }
      const endpoint = isRegister ? '/api/auth/register' : '/api/auth/login';
      const data = await apiFetch(endpoint, { method: 'POST', body: payload, auth: false });
      setAuth(data.token, data.user);
      toast(isRegister ? `Welcome to StudyAI, ${data.user.name}!` : `Welcome back, ${data.user.name}!`, 'success');
      onSuccess(data.user);
    } catch (err) {
      errBox.textContent = err.message;
      errBox.style.display = 'block';
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = origText;
    }
  };
}
