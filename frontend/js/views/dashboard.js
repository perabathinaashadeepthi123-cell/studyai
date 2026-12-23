// Student Dashboard — KPIs, Personalized Recommendations, Subject Mastery & Activity
import { apiFetch } from '../api.js';
import { renderProgressRing } from '../charts.js';
import { escapeHtml, formatDate, icon, loadingState, toast } from '../ui.js';

export async function renderDashboard(container, { onUserUpdate }) {
  container.innerHTML = loadingState('Preparing your personalized dashboard...');
  let data;
  try {
    data = await apiFetch('/api/dashboard');
    onUserUpdate?.(data.user);
  } catch (err) {
    container.innerHTML = `<div class="card empty-state"><p>${escapeHtml(err.message)}</p></div>`;
    return;
  }

  const { user, stats, recommendations, weak_topics, subject_mastery, recent_attempts, activity, summary_insight } = data;
  const firstName = (user.name || 'Student').split(' ')[0];
  const compPct = stats.materials_total ? Math.round((stats.materials_completed / stats.materials_total) * 100) : 0;

  container.innerHTML = `
    <div class="stack-lg">
      <!-- Hero Welcome Banner -->
      <div class="card-hero">
        <div class="row-between" style="flex-wrap:wrap;gap:18px;position:relative;z-index:1">
          <div style="max-width:650px">
            <div style="display:inline-flex;align-items:center;gap:6px;padding:4px 12px;border-radius:99px;background:rgba(255,255,255,0.18);font-size:0.78rem;font-weight:700;margin-bottom:10px">
              ${icon('sparkles', 14)} AI Learning Insight
            </div>
            <h2 style="font-size:1.65rem;font-weight:800">Good to see you, ${escapeHtml(firstName)}! 👋</h2>
            <p style="margin-top:8px;opacity:0.92;font-size:0.95rem">${escapeHtml(summary_insight)}</p>
          </div>
          <div class="row-wrap">
            <a href="#/tutor" class="btn btn-white">${icon('sparkles', 16)} Ask AI Tutor</a>
            <a href="#/quizzes" class="btn" style="background:rgba(255,255,255,0.18);color:#fff;border:1px solid rgba(255,255,255,0.3)">${icon('quiz', 16)} Take a Quiz</a>
          </div>
        </div>
      </div>

      <!-- KPI Strip -->
      <div class="grid-4">
        <div class="card kpi-card">
          <div class="kpi-top">
            <span class="kpi-label">Average Quiz Score</span>
            <div class="kpi-icon" style="background:var(--primary-soft);color:var(--primary)">${icon('target', 18)}</div>
          </div>
          <div class="kpi-value">${stats.avg_score}%</div>
          <div class="kpi-sub">${stats.quizzes_taken} attempts · Best ${stats.best_score}%</div>
        </div>
        <div class="card kpi-card">
          <div class="kpi-top">
            <span class="kpi-label">Lessons Completed</span>
            <div class="kpi-icon" style="background:var(--success-soft);color:var(--success)">${icon('book', 18)}</div>
          </div>
          <div class="kpi-value">${stats.materials_completed}<span style="font-size:1rem;color:var(--text-muted);font-weight:600"> / ${stats.materials_total}</span></div>
          <div class="kpi-sub">${compPct}% complete · ${stats.bookmarked_count} saved</div>
        </div>
        <div class="card kpi-card">
          <div class="kpi-top">
            <span class="kpi-label">Study Streak</span>
            <div class="kpi-icon" style="background:var(--warning-soft);color:var(--warning)">${icon('flame', 18)}</div>
          </div>
          <div class="kpi-value">${stats.streak_days} <span style="font-size:1rem;font-weight:600;color:var(--text-muted)">days</span></div>
          <div class="kpi-sub">Goal: ${user.daily_target_mins} min / day</div>
        </div>
        <div class="card kpi-card">
          <div class="kpi-top">
            <span class="kpi-label">Total XP Points</span>
            <div class="kpi-icon" style="background:var(--info-soft);color:var(--info)">${icon('trophy', 18)}</div>
          </div>
          <div class="kpi-value">${stats.xp_points.toLocaleString()}</div>
          <div class="kpi-sub">${stats.doubts_asked} AI doubts solved</div>
        </div>
      </div>

      <!-- Main Grid: Recommendations + Mastery -->
      <div class="grid-dash">
        <div class="stack-lg">
          <div class="card stack-md">
            <div class="row-between">
              <div>
                <h3 style="font-size:1.12rem">Personalized Recommendations</h3>
                <p style="font-size:0.83rem;color:var(--text-muted)">Dynamically ranked from your quiz scores &amp; lesson progress</p>
              </div>
              <a href="#/materials" class="btn btn-ghost btn-sm">View all ${icon('arrowRight', 14)}</a>
            </div>
            <div class="stack-sm">
              ${recommendations.length ? recommendations.map(rec => {
                const badgeClass = rec.category === 'weak_area' || rec.category === 'retake'
                  ? 'badge-danger'
                  : rec.category === 'ai_coach'
                    ? 'badge-warning'
                    : rec.category === 'ready_quiz'
                      ? 'badge-success'
                      : 'badge-primary';
                const catLabel = {
                  weak_area: 'Weak Area Focus',
                  retake: 'Recommended Retake',
                  ai_coach: 'AI Tutor Coach',
                  ready_quiz: 'Ready to Test',
                  quick_win: 'Quick Win',
                  strengthen: 'Level Up',
                  diagnostic: 'Diagnostic',
                  continue: 'Continue Path',
                  core_path: 'Core Path',
                  assessment: 'Assessment',
                }[rec.category] || 'Recommended';
                return `
                  <div class="rec-item">
                    <div style="min-width:0;flex:1">
                      <div class="row-wrap" style="gap:6px;margin-bottom:5px">
                        <span class="badge ${badgeClass}">${catLabel}</span>
                        <span class="badge badge-muted">${escapeHtml(rec.subject_name)}</span>
                        <span style="font-size:0.74rem;color:var(--text-muted)">${rec.est_minutes} min</span>
                      </div>
                      <div style="font-weight:700;font-size:0.95rem">${escapeHtml(rec.title)}</div>
                      <div style="font-size:0.82rem;color:var(--text-secondary);margin-top:2px">${escapeHtml(rec.reason)}</div>
                    </div>
                    <button class="btn ${rec.type === 'tutor' ? 'btn-primary' : 'btn-secondary'} btn-sm rec-action-btn"
                            data-route="${escapeHtml(rec.route)}"
                            data-prompt="${escapeHtml(rec.suggested_prompt || '')}">
                      ${escapeHtml(rec.action_label)}
                    </button>
                  </div>`;
              }).join('') : `<div class="empty-state">You're all caught up! Great work.</div>`}
            </div>
          </div>

          <!-- Recent Quiz Scores -->
          <div class="card stack-md">
            <div class="row-between">
              <h3 style="font-size:1.12rem">Recent Quiz Results</h3>
              <a href="#/progress" class="btn btn-ghost btn-sm">Full analytics ${icon('arrowRight', 14)}</a>
            </div>
            ${recent_attempts.length ? `
              <div class="table-wrap">
                <table class="table">
                  <thead>
                    <tr><th>Assessment</th><th>Score</th><th>Status</th><th>Date</th></tr>
                  </thead>
                  <tbody>
                    ${recent_attempts.map(a => `
                      <tr>
                        <td>
                          <div style="font-weight:600">${escapeHtml(a.quiz_title)}</div>
                          <div style="font-size:0.76rem;color:var(--text-muted)">${escapeHtml(a.subject_name)}</div>
                        </td>
                        <td style="font-weight:800">${a.score_pct}%</td>
                        <td><span class="badge ${a.passed ? 'badge-success' : 'badge-danger'}">${a.passed ? 'Passed' : 'Review'}</span></td>
                        <td style="color:var(--text-muted);font-size:0.82rem">${formatDate(a.created_at)}</td>
                      </tr>
                    `).join('')}
                  </tbody>
                </table>
              </div>
            ` : `<div class="empty-state">No quiz attempts yet. <a href="#/quizzes">Start your first quiz →</a></div>`}
          </div>
        </div>

        <!-- Right Column: Subject Mastery + Weak Topics + Activity -->
        <div class="stack-lg">
          <div class="card stack-md">
            <h3 style="font-size:1.12rem">Subject Mastery</h3>
            <div class="grid-2" style="gap:12px">
              ${subject_mastery.map(s => `
                <a href="#/materials?subject=${s.subject_id}" class="card" style="padding:14px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:6px;color:var(--text)">
                  ${renderProgressRing(s.mastery_pct, s.color, 74, 7)}
                  <div style="font-weight:700;font-size:0.84rem;line-height:1.25">${escapeHtml(s.name)}</div>
                  <div style="font-size:0.72rem;color:var(--text-muted)">${s.materials_done}/${s.materials_total} lessons · ${escapeHtml(s.status)}</div>
                </a>
              `).join('')}
            </div>
          </div>

          ${weak_topics.length ? `
            <div class="card stack-md">
              <h3 style="font-size:1.05rem">Topics to Strengthen</h3>
              <div class="stack-sm">
                ${weak_topics.map(wt => `
                  <div class="row-between" style="padding:10px 12px;border-radius:10px;background:var(--bg-muted)">
                    <div>
                      <div style="font-weight:700;font-size:0.86rem">${escapeHtml(wt.topic_tag)}</div>
                      <div style="font-size:0.74rem;color:var(--text-muted)">${escapeHtml(wt.subject_name)} · ${wt.accuracy_pct}% accuracy</div>
                    </div>
                    <button class="btn btn-primary btn-sm weak-ask-btn" data-prompt="${escapeHtml(wt.suggested_prompt)}">Ask AI</button>
                  </div>
                `).join('')}
              </div>
            </div>
          ` : ''}

          <div class="card stack-md">
            <h3 style="font-size:1.05rem">Recent Activity</h3>
            <div class="stack-sm">
              ${activity.length ? activity.map(act => `
                <div class="row-between" style="font-size:0.84rem;padding-bottom:8px;border-bottom:1px solid var(--border)">
                  <div style="min-width:0">
                    <div style="font-weight:500">${escapeHtml(act.description)}</div>
                    <div style="font-size:0.73rem;color:var(--text-muted)">${formatDate(act.created_at)}</div>
                  </div>
                  ${act.xp_delta ? `<span class="badge badge-primary">+${act.xp_delta} XP</span>` : ''}
                </div>
              `).join('') : `<p style="color:var(--text-muted);font-size:0.85rem">No activity recorded yet.</p>`}
            </div>
          </div>
        </div>
      </div>
    </div>
  `;

  container.querySelectorAll('.rec-action-btn').forEach(btn => {
    btn.onclick = () => {
      const prompt = btn.dataset.prompt;
      if (prompt) sessionStorage.setItem('studyai_pending_prompt', prompt);
      window.location.hash = btn.dataset.route;
    };
  });
  container.querySelectorAll('.weak-ask-btn').forEach(btn => {
    btn.onclick = () => {
      sessionStorage.setItem('studyai_pending_prompt', btn.dataset.prompt);
      toast('Loaded topic prompt into AI Tutor', 'info');
      window.location.hash = '#/tutor';
    };
  });
}
