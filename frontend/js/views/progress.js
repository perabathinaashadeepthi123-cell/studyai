// Quiz Scores, Progress Tracking Analytics, Topic Accuracy & Leaderboard
import { apiFetch } from '../api.js';
import { renderBarChart, renderLineChart } from '../charts.js';
import { escapeHtml, formatDate, formatDuration, icon, initials, loadingState, openModal, toast } from '../ui.js';

export async function renderProgress(container) {
  container.innerHTML = loadingState('Analyzing your learning progress...');
  let prog, lb;
  try {
    [prog, lb] = await Promise.all([apiFetch('/api/progress'), apiFetch('/api/leaderboard')]);
  } catch (err) {
    container.innerHTML = `<div class="card empty-state">${escapeHtml(err.message)}</div>`;
    return;
  }

  container.innerHTML = `
    <div class="stack-lg">
      <div class="row-between" style="flex-wrap:wrap;gap:12px">
        <div>
          <h2 style="font-size:1.45rem;font-weight:800">Quiz Scores &amp; Progress Tracking</h2>
          <p style="color:var(--text-muted);font-size:0.9rem">Monitor score growth, subject mastery, topic-level accuracy, and peer rankings</p>
        </div>
        <button class="btn btn-secondary no-print" id="print-report-btn">Print / Save Report PDF</button>
      </div>

      <div class="grid-2">
        <div class="card stack-sm">
          <div class="row-between">
            <h3 style="font-size:1.08rem">Score Trend Over Time</h3>
            <span class="badge badge-primary">${prog.score_trend.length} attempts</span>
          </div>
          ${renderLineChart(prog.score_trend, 230)}
        </div>

        <div class="card stack-sm">
          <div class="row-between">
            <h3 style="font-size:1.08rem">Mastery by Subject</h3>
            <span class="badge badge-info">Quiz + Lessons</span>
          </div>
          ${renderBarChart(prog.subject_mastery, 'mastery_pct', 'name', 220)}
        </div>
      </div>

      <div class="grid-dash">
        <div class="card stack-md">
          <h3 style="font-size:1.08rem">Complete Attempt History</h3>
          ${prog.attempts.length ? `
            <div class="table-wrap">
              <table class="table">
                <thead>
                  <tr><th>Quiz</th><th>Score</th><th>Time</th><th>XP</th><th>Status</th><th></th></tr>
                </thead>
                <tbody>
                  ${prog.attempts.map(a => `
                    <tr>
                      <td>
                        <div style="font-weight:700">${escapeHtml(a.quiz_title)}</div>
                        <div style="font-size:0.75rem;color:var(--text-muted)">${escapeHtml(a.subject_name)} · ${formatDate(a.created_at)}</div>
                      </td>
                      <td style="font-weight:800">${a.score_pct}%<div style="font-size:0.72rem;color:var(--text-muted);font-weight:500">${a.correct_count}/${a.total_questions}</div></td>
                      <td style="font-size:0.82rem;color:var(--text-muted)">${formatDuration(a.time_taken_secs)}</td>
                      <td><span class="badge badge-primary">+${a.xp_earned}</span></td>
                      <td><span class="badge ${a.passed ? 'badge-success' : 'badge-danger'}">${a.passed ? 'Passed' : 'Review'}</span></td>
                      <td><button class="btn btn-ghost btn-sm review-att-btn" data-id="${a.id}">Review</button></td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
          ` : `<div class="empty-state">No assessments completed yet. <a href="#/quizzes">Take your first quiz →</a></div>`}
        </div>

        <div class="stack-lg">
          <div class="card stack-md">
            <h3 style="font-size:1.05rem">Topic Accuracy Breakdown</h3>
            ${prog.topic_accuracy.length ? `
              <div class="stack-sm">
                ${prog.topic_accuracy.slice(0, 8).map(t => {
                  const col = t.accuracy_pct >= 80 ? 'var(--success)' : t.accuracy_pct >= 60 ? 'var(--warning)' : 'var(--danger)';
                  return `
                    <div>
                      <div class="row-between" style="font-size:0.83rem;margin-bottom:4px">
                        <span style="font-weight:600">${escapeHtml(t.topic)}</span>
                        <span style="font-weight:700;color:${col}">${t.accuracy_pct}% (${t.correct}/${t.total})</span>
                      </div>
                      <div class="progress-track"><div class="progress-fill" style="width:${t.accuracy_pct}%;background:${col}"></div></div>
                    </div>`;
                }).join('')}
              </div>
            ` : `<p style="font-size:0.84rem;color:var(--text-muted)">Answer quiz questions to unlock topic accuracy analytics.</p>`}
          </div>

          <div class="card stack-md">
            <div class="row-between">
              <h3 style="font-size:1.05rem">${icon('trophy', 17)} Student Leaderboard</h3>
              <span class="badge badge-warning">Top XP</span>
            </div>
            <div class="stack-sm">
              ${lb.leaderboard.map((u, idx) => `
                <div class="row-between" style="padding:8px 10px;border-radius:10px;background:${idx === 0 ? 'var(--warning-soft)' : 'var(--bg-muted)'}">
                  <div class="row" style="min-width:0">
                    <span style="font-weight:800;width:20px;text-align:center;color:var(--text-muted)">${idx + 1}</span>
                    <div class="avatar" style="width:30px;height:30px;font-size:0.74rem;background:${escapeHtml(u.avatar_color)}">${initials(u.name)}</div>
                    <div style="min-width:0">
                      <div style="font-weight:700;font-size:0.85rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${escapeHtml(u.name)}</div>
                      <div style="font-size:0.72rem;color:var(--text-muted)">${u.avg_score}% avg · ${u.streak_days}d streak</div>
                    </div>
                  </div>
                  <span style="font-weight:800;font-size:0.86rem;color:var(--primary)">${u.xp_points.toLocaleString()} XP</span>
                </div>
              `).join('')}
            </div>
          </div>
        </div>
      </div>
    </div>
  `;

  container.querySelector('#print-report-btn').onclick = () => window.print();

  container.querySelectorAll('.review-att-btn').forEach(btn => {
    btn.onclick = async () => {
      try {
        const res = await apiFetch(`/api/attempts/${btn.dataset.id}`);
        const a = res.attempt;
        const html = `
          <div class="stack-md">
            <div class="row-between" style="padding:12px 14px;border-radius:12px;background:var(--bg-muted)">
              <div>
                <div style="font-weight:800;font-size:1.1rem">${a.score_pct}% (${a.correct_count}/${a.total_questions})</div>
                <div style="font-size:0.8rem;color:var(--text-muted)">${escapeHtml(a.subject_name)} · ${formatDuration(a.time_taken_secs)}</div>
              </div>
              <span class="badge ${a.passed ? 'badge-success' : 'badge-danger'}">${a.passed ? 'Passed' : 'Review'}</span>
            </div>
            ${a.results.map((r, i) => `
              <div style="padding:12px;border-radius:10px;border:1px solid var(--border);border-left:4px solid ${r.is_correct ? 'var(--success)' : 'var(--danger)'}">
                <div style="font-size:0.74rem;font-weight:700;color:var(--text-muted)">Q${i + 1} · ${escapeHtml(r.topic_tag)}</div>
                <div style="font-weight:700;margin:4px 0">${escapeHtml(r.prompt)}</div>
                <div style="font-size:0.84rem;color:var(--success)">✓ Correct: ${escapeHtml((r.options || [])[r.correct_index] || '')}</div>
                ${!r.is_correct ? `<div style="font-size:0.84rem;color:var(--danger)">✗ Your answer: ${escapeHtml((r.options || [])[r.selected_index] || 'Skipped')}</div>` : ''}
                ${r.explanation ? `<div style="font-size:0.8rem;color:var(--text-secondary);margin-top:4px">${escapeHtml(r.explanation)}</div>` : ''}
              </div>
            `).join('')}
          </div>`;
        openModal(a.quiz_title, html);
      } catch (err) { toast(err.message, 'error'); }
    };
  });
}
