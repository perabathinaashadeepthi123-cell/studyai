// Online Quizzes Catalog, Timed Assessment Runner & Instant Detailed Review
import { apiFetch } from '../api.js';
import { escapeHtml, formatDuration, icon, loadingState, toast } from '../ui.js';

export async function renderQuizzes(container) {
  container.innerHTML = loadingState('Loading quizzes & assessments...');
  let data, subjectsData;
  try {
    [data, subjectsData] = await Promise.all([apiFetch('/api/quizzes'), apiFetch('/api/subjects')]);
  } catch (err) {
    container.innerHTML = `<div class="card empty-state">${escapeHtml(err.message)}</div>`;
    return;
  }

  let selectedSubject = '';
  let selectedDiff = '';

  const paint = () => {
    const filtered = data.quizzes.filter(q => {
      if (selectedSubject && String(q.subject_id) !== String(selectedSubject)) return false;
      if (selectedDiff && q.difficulty !== selectedDiff) return false;
      return true;
    });
    const grid = container.querySelector('#quiz-grid');
    if (!filtered.length) {
      grid.innerHTML = `<div class="card empty-state" style="grid-column:1/-1">No quizzes match the selected filters.</div>`;
      return;
    }
    grid.innerHTML = filtered.map(q => {
      const hasBest = q.best_score !== null && q.best_score !== undefined;
      const passed = hasBest && q.best_score >= q.passing_score;
      return `
        <div class="card card-hover stack-sm" style="display:flex;flex-direction:column;justify-content:space-between">
          <div class="stack-sm">
            <div class="row-between">
              <span class="badge" style="background:${escapeHtml(q.subject_color)}1a;color:${escapeHtml(q.subject_color)}">${escapeHtml(q.subject_name)}</span>
              <span class="badge badge-muted">${escapeHtml(q.difficulty)}</span>
            </div>
            <h3 style="font-size:1.1rem">${escapeHtml(q.title)}</h3>
            <p style="font-size:0.86rem;color:var(--text-secondary)">${escapeHtml(q.description)}</p>
          </div>
          <div class="stack-sm" style="margin-top:12px;padding-top:12px;border-top:1px solid var(--border)">
            <div class="row-between" style="font-size:0.8rem;color:var(--text-muted)">
              <span>${q.question_count} questions · ${q.time_limit_mins} min</span>
              <span>Pass: ${q.passing_score}%</span>
            </div>
            <div class="row-between">
              ${hasBest
                ? `<span class="badge ${passed ? 'badge-success' : 'badge-warning'}">Best: ${q.best_score}% (${q.attempt_count} try)</span>`
                : `<span class="badge badge-info">Not Attempted</span>`}
              <a href="#/quiz/${q.id}" class="btn btn-primary btn-sm" ${q.question_count === 0 ? 'style="pointer-events:none;opacity:0.5"' : ''}>
                ${hasBest ? 'Retake Quiz' : 'Start Quiz'} ${icon('arrowRight', 14)}
              </a>
            </div>
          </div>
        </div>`;
    }).join('');
  };

  container.innerHTML = `
    <div class="stack-lg">
      <div>
        <h2 style="font-size:1.45rem;font-weight:800">Online Quizzes &amp; Assessments</h2>
        <p style="color:var(--text-muted);font-size:0.9rem">Timed multiple-choice assessments with instant auto-grading, explanations &amp; XP rewards</p>
      </div>
      <div class="card row-wrap" style="padding:14px 16px">
        <select class="select" id="qz-subj" style="width:auto;min-width:200px">
          <option value="">All Subjects</option>
          ${subjectsData.subjects.map(s => `<option value="${s.id}">${escapeHtml(s.name)}</option>`).join('')}
        </select>
        <select class="select" id="qz-diff" style="width:auto;min-width:160px">
          <option value="">All Difficulties</option>
          <option value="Beginner">Beginner</option>
          <option value="Intermediate">Intermediate</option>
          <option value="Advanced">Advanced</option>
        </select>
      </div>
      <div class="grid-3" id="quiz-grid"></div>
    </div>
  `;

  paint();
  container.querySelector('#qz-subj').onchange = (e) => { selectedSubject = e.target.value; paint(); };
  container.querySelector('#qz-diff').onchange = (e) => { selectedDiff = e.target.value; paint(); };
}

export async function renderQuizRunner(container, { id, onXpUpdate, registerCleanup }) {
  container.innerHTML = loadingState('Preparing assessment...');
  let data;
  try {
    data = await apiFetch(`/api/quizzes/${id}`);
  } catch (err) {
    container.innerHTML = `<div class="card empty-state"><p>${escapeHtml(err.message)}</p><a href="#/quizzes" class="btn btn-secondary">Back to Quizzes</a></div>`;
    return;
  }

  const { quiz, questions } = data;
  if (!questions.length) {
    container.innerHTML = `<div class="card empty-state"><p>This quiz doesn't have any questions yet.</p><a href="#/quizzes" class="btn btn-secondary">Back</a></div>`;
    return;
  }

  let currentIdx = 0;
  const answers = {};
  let remainingSecs = quiz.time_limit_mins * 60;
  const startTime = Date.now();
  let submitted = false;

  const timerId = setInterval(() => {
    if (submitted) return;
    remainingSecs = Math.max(0, remainingSecs - 1);
    const pill = container.querySelector('#quiz-timer');
    if (pill) {
      const m = Math.floor(remainingSecs / 60);
      const s = remainingSecs % 60;
      pill.textContent = `⏱ ${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
      pill.classList.toggle('urgent', remainingSecs <= 60);
    }
    if (remainingSecs === 0) {
      clearInterval(timerId);
      toast('Time is up! Submitting your quiz...', 'info');
      submitQuiz();
    }
  }, 1000);
  registerCleanup?.(() => clearInterval(timerId));

  const renderResults = (attempt) => {
    const passed = attempt.passed;
    container.innerHTML = `
      <div class="stack-lg">
        <div class="card-hero" style="background:${passed ? 'linear-gradient(135deg,#059669,#10b981)' : 'linear-gradient(135deg,#e11d48,#f43f5e)'}">
          <div class="row-between" style="flex-wrap:wrap;gap:16px;position:relative;z-index:1">
            <div>
              <span class="badge" style="background:rgba(255,255,255,0.22);color:#fff;margin-bottom:8px">${passed ? 'ASSESSMENT PASSED' : 'NEEDS REVIEW'}</span>
              <h2 style="font-size:1.85rem;font-weight:800">${attempt.score_pct}% — ${attempt.correct_count} / ${attempt.total_questions} Correct</h2>
              <p style="opacity:0.92;margin-top:6px">${escapeHtml(attempt.quiz_title)} · Time: ${formatDuration(attempt.time_taken_secs)} · Passing: ${attempt.passing_score}%</p>
            </div>
            <div style="text-align:right">
              <div style="font-size:2rem;font-weight:800">+${attempt.xp_earned} XP</div>
              <div style="opacity:0.88;font-size:0.84rem">Earned for this attempt</div>
            </div>
          </div>
        </div>

        <div class="row-wrap">
          <button type="button" class="btn btn-primary" id="retake-quiz-btn">Retake Quiz</button>
          <a href="#/progress" class="btn btn-secondary">View Progress Analytics</a>
          <a href="#/dashboard" class="btn btn-ghost">Back to Dashboard</a>
        </div>

        <div class="stack-md">
          <h3 style="font-size:1.15rem">Detailed Question Review</h3>
          ${attempt.results.map((r, i) => `
            <div class="card stack-sm" style="border-left:4px solid ${r.is_correct ? 'var(--success)' : 'var(--danger)'}">
              <div class="row-between">
                <span style="font-weight:700;font-size:0.82rem;color:var(--text-muted)">Question ${i + 1} · ${escapeHtml(r.topic_tag)}</span>
                <span class="badge ${r.is_correct ? 'badge-success' : 'badge-danger'}">${r.is_correct ? 'Correct' : 'Incorrect'}</span>
              </div>
              <div style="font-weight:700;font-size:1rem">${escapeHtml(r.prompt)}</div>
              <div class="stack-sm">
                ${r.options.map((opt, oi) => {
                  let cls = '';
                  if (oi === r.correct_index) cls = 'correct';
                  else if (oi === r.selected_index && !r.is_correct) cls = 'wrong';
                  return `<div class="quiz-option ${cls}" style="cursor:default;padding:10px 14px">
                    <span class="opt-letter">${String.fromCharCode(65 + oi)}</span>
                    <span>${escapeHtml(opt)}</span>
                    ${oi === r.correct_index ? `<span class="badge badge-success" style="margin-left:auto">Answer</span>` : ''}
                    ${oi === r.selected_index && !r.is_correct ? `<span class="badge badge-danger" style="margin-left:auto">Your pick</span>` : ''}
                  </div>`;
                }).join('')}
              </div>
              ${r.explanation ? `<div style="font-size:0.86rem;color:var(--text-secondary);background:var(--bg-muted);padding:10px 12px;border-radius:10px"><strong>Explanation:</strong> ${escapeHtml(r.explanation)}</div>` : ''}
            </div>
          `).join('')}
        </div>
      </div>
    `;
    const retakeBtn = container.querySelector('#retake-quiz-btn');
    if (retakeBtn) {
      retakeBtn.onclick = () => renderQuizRunner(container, { id, onXpUpdate, registerCleanup });
    }
  };

  const submitQuiz = async () => {
    if (submitted) return;
    submitted = true;
    clearInterval(timerId);
    const elapsed = Math.round((Date.now() - startTime) / 1000);
    container.innerHTML = loadingState('Grading your answers & updating recommendations...');
    try {
      const res = await apiFetch(`/api/quizzes/${quiz.id}/submit`, {
        method: 'POST',
        body: { answers, time_taken_secs: elapsed },
      });
      if (res.xp_points !== undefined) onXpUpdate?.(res.xp_points);
      toast(`Quiz graded: ${res.attempt.score_pct}% (+${res.attempt.xp_earned} XP)`, res.attempt.passed ? 'success' : 'info');
      renderResults(res.attempt);
    } catch (err) {
      submitted = false;
      toast(err.message, 'error');
      paintQuestion();
    }
  };

  const paintQuestion = () => {
    const q = questions[currentIdx];
    const answeredCount = Object.keys(answers).length;
    const progressPct = ((currentIdx + 1) / questions.length) * 100;
    const m = Math.floor(remainingSecs / 60);
    const s = remainingSecs % 60;

    container.innerHTML = `
      <div class="stack-lg" style="max-width:860px;margin:0 auto">
        <div class="row-between" style="flex-wrap:wrap;gap:12px">
          <div>
            <a href="#/quizzes" class="btn btn-ghost btn-sm" style="margin-bottom:4px">← Exit Quiz</a>
            <h2 style="font-size:1.35rem;font-weight:800">${escapeHtml(quiz.title)}</h2>
            <div style="font-size:0.82rem;color:var(--text-muted)">${escapeHtml(quiz.subject_name)} · Question ${currentIdx + 1} of ${questions.length} · ${answeredCount} answered</div>
          </div>
          <div class="timer-pill ${remainingSecs <= 60 ? 'urgent' : ''}" id="quiz-timer">
            ⏱ ${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}
          </div>
        </div>

        <div class="progress-track"><div class="progress-fill" style="width:${progressPct}%"></div></div>

        <div class="card stack-md" style="padding:28px">
          <div class="row-between">
            <span class="badge badge-primary">${escapeHtml(q.topic_tag)}</span>
            <span class="badge badge-muted">${escapeHtml(q.difficulty)} · ${q.points} pts</span>
          </div>
          <h3 style="font-size:1.2rem;line-height:1.4">${escapeHtml(q.prompt)}</h3>
          <div class="stack-sm">
            ${q.options.map((opt, idx) => `
              <button type="button" class="quiz-option ${answers[q.id] === idx ? 'selected' : ''}" data-idx="${idx}">
                <span class="opt-letter">${String.fromCharCode(65 + idx)}</span>
                <span style="font-weight:500">${escapeHtml(opt)}</span>
              </button>
            `).join('')}
          </div>
        </div>

        <!-- Question Jumper -->
        <div class="row-between" style="flex-wrap:wrap;gap:12px">
          <div class="row-wrap" style="gap:6px">
            ${questions.map((qq, idx) => `
              <button class="btn btn-sm ${idx === currentIdx ? 'btn-primary' : answers[qq.id] !== undefined ? 'btn-success' : 'btn-secondary'} jump-btn"
                      data-jump="${idx}" style="width:36px;padding:6px 0">${idx + 1}</button>
            `).join('')}
          </div>
          <div class="row">
            <button class="btn btn-secondary" id="prev-q-btn" ${currentIdx === 0 ? 'disabled' : ''}>Previous</button>
            ${currentIdx < questions.length - 1
              ? `<button class="btn btn-primary" id="next-q-btn">Next Question ${icon('arrowRight', 15)}</button>`
              : `<button class="btn btn-success" id="submit-q-btn">Submit Assessment</button>`}
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll('.quiz-option').forEach(btn => {
      btn.onclick = () => {
        answers[q.id] = Number(btn.dataset.idx);
        paintQuestion();
      };
    });
    container.querySelectorAll('.jump-btn').forEach(btn => {
      btn.onclick = () => { currentIdx = Number(btn.dataset.jump); paintQuestion(); };
    });
    const prev = container.querySelector('#prev-q-btn');
    if (prev) prev.onclick = () => { if (currentIdx > 0) { currentIdx--; paintQuestion(); } };
    const next = container.querySelector('#next-q-btn');
    if (next) next.onclick = () => { if (currentIdx < questions.length - 1) { currentIdx++; paintQuestion(); } };
    const sub = container.querySelector('#submit-q-btn');
    if (sub) sub.onclick = submitQuiz;
  };

  paintQuestion();
}
