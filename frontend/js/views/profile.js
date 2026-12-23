// Student Profile & Learning Goal Preferences
import { apiFetch, updateCachedUser } from '../api.js';
import { escapeHtml, formatDate, initials, toast } from '../ui.js';

const COLORS = ['#6366f1', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#f43f5e'];

export async function renderProfile(container, { user, onUserUpdate }) {
  let selectedColor = user.avatar_color || '#6366f1';

  container.innerHTML = `
    <div class="stack-lg" style="max-width:760px">
      <div>
        <h2 style="font-size:1.45rem;font-weight:800">Profile &amp; Learning Goals</h2>
        <p style="color:var(--text-muted);font-size:0.9rem">Customize your study profile, daily targets, and avatar color</p>
      </div>

      <div class="card row-between" style="flex-wrap:wrap;gap:16px">
        <div class="row" style="gap:16px">
          <div class="avatar avatar-lg" id="prof-avatar-preview" style="background:${escapeHtml(selectedColor)}">${initials(user.name)}</div>
          <div>
            <h3 style="font-size:1.25rem">${escapeHtml(user.name)}</h3>
            <div style="font-size:0.88rem;color:var(--text-muted)">${escapeHtml(user.email)}</div>
            <div class="row-wrap" style="margin-top:6px">
              <span class="badge badge-primary" style="text-transform:capitalize">${escapeHtml(user.role)}</span>
              <span class="badge badge-warning">🔥 ${user.streak_days}d streak</span>
              <span class="badge badge-success">⚡ ${user.xp_points.toLocaleString()} XP</span>
            </div>
          </div>
        </div>
        <div style="font-size:0.8rem;color:var(--text-muted)">Joined ${formatDate(user.created_at)}</div>
      </div>

      <form class="card stack-md" id="profile-form">
        <div class="grid-2">
          <div class="field">
            <label for="pf-name">Full Name</label>
            <input class="input" id="pf-name" value="${escapeHtml(user.name)}" required minlength="2" />
          </div>
          <div class="field">
            <label for="pf-grade">Academic Level / Program</label>
            <input class="input" id="pf-grade" value="${escapeHtml(user.grade_level)}" />
          </div>
        </div>
        <div class="field">
          <label for="pf-goal">Primary Learning Goal</label>
          <input class="input" id="pf-goal" value="${escapeHtml(user.learning_goal)}" />
        </div>
        <div class="grid-2">
          <div class="field">
            <label for="pf-target">Daily Study Target (minutes)</label>
            <input class="input" id="pf-target" type="number" min="10" max="300" value="${escapeHtml(user.daily_target_mins)}" />
          </div>
          <div class="field">
            <label>Avatar Color</label>
            <div class="row-wrap" style="padding-top:6px">
              ${COLORS.map(c => `
                <button type="button" class="color-swatch" data-color="${c}"
                        style="width:30px;height:30px;border-radius:50%;border:3px solid ${c === selectedColor ? 'var(--text)' : 'transparent'};background:${c};cursor:pointer"></button>
              `).join('')}
            </div>
          </div>
        </div>
        <div>
          <button type="submit" class="btn btn-primary" id="pf-save-btn">Save Changes</button>
        </div>
      </form>
    </div>
  `;

  container.querySelectorAll('.color-swatch').forEach(btn => {
    btn.onclick = () => {
      selectedColor = btn.dataset.color;
      container.querySelector('#prof-avatar-preview').style.background = selectedColor;
      container.querySelectorAll('.color-swatch').forEach(b => {
        b.style.borderColor = b.dataset.color === selectedColor ? 'var(--text)' : 'transparent';
      });
    };
  });

  container.querySelector('#profile-form').onsubmit = async (e) => {
    e.preventDefault();
    const btn = container.querySelector('#pf-save-btn');
    btn.disabled = true;
    try {
      const res = await apiFetch('/api/auth/profile', {
        method: 'PUT',
        body: {
          name: container.querySelector('#pf-name').value.trim(),
          grade_level: container.querySelector('#pf-grade').value.trim(),
          learning_goal: container.querySelector('#pf-goal').value.trim(),
          daily_target_mins: Number(container.querySelector('#pf-target').value),
          avatar_color: selectedColor,
        },
      });
      updateCachedUser(res.user);
      onUserUpdate?.(res.user);
      toast('Profile updated successfully!', 'success');
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      btn.disabled = false;
    }
  };
}
