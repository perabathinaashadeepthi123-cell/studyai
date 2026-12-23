// Subject-Wise Learning Materials Library & Lesson Reader
import { apiFetch } from '../api.js';
import { escapeHtml, icon, loadingState, renderMarkdown, toast } from '../ui.js';

export async function renderMaterials(container, { query = {}, onXpUpdate }) {
  container.innerHTML = loadingState('Loading learning library...');
  let subjectsData, matsData;
  const activeSubject = query.subject || '';
  let activeDiff = '';
  let bookmarkedOnly = false;
  let searchText = '';

  try {
    [subjectsData, matsData] = await Promise.all([
      apiFetch('/api/subjects'),
      apiFetch(`/api/materials${activeSubject ? `?subject_id=${encodeURIComponent(activeSubject)}` : ''}`),
    ]);
  } catch (err) {
    container.innerHTML = `<div class="card empty-state">${escapeHtml(err.message)}</div>`;
    return;
  }

  let selectedSubject = activeSubject;

  const paintList = () => {
    const filtered = matsData.materials.filter(m => {
      if (selectedSubject && String(m.subject_id) !== String(selectedSubject)) return false;
      if (activeDiff && m.difficulty !== activeDiff) return false;
      if (bookmarkedOnly && !m.bookmarked) return false;
      if (searchText) {
        const hay = `${m.title} ${m.summary} ${m.subject_name}`.toLowerCase();
        if (!hay.includes(searchText.toLowerCase())) return false;
      }
      return true;
    });
    const grid = container.querySelector('#materials-grid');
    if (!filtered.length) {
      grid.innerHTML = `<div class="card empty-state" style="grid-column:1/-1">No lessons match your filters. Try clearing search or difficulty.</div>`;
      return;
    }
    grid.innerHTML = filtered.map(m => `
      <div class="card card-hover stack-sm" style="display:flex;flex-direction:column;justify-content:space-between">
        <div class="stack-sm">
          <div class="row-between">
            <span class="badge" style="background:${escapeHtml(m.subject_color)}1a;color:${escapeHtml(m.subject_color)}">${escapeHtml(m.subject_name)}</span>
            <button class="icon-btn bm-btn" style="width:30px;height:30px;border-radius:8px;${m.bookmarked ? 'color:var(--warning);border-color:var(--warning)' : ''}"
                    data-id="${m.id}" title="${m.bookmarked ? 'Remove bookmark' : 'Bookmark lesson'}">
              ${icon('bookmark', 14)}
            </button>
          </div>
          <h3 style="font-size:1.05rem">${escapeHtml(m.title)}</h3>
          <p style="font-size:0.85rem;color:var(--text-secondary)">${escapeHtml(m.summary)}</p>
        </div>
        <div class="stack-sm" style="margin-top:12px;padding-top:12px;border-top:1px solid var(--border)">
          <div class="row-between" style="font-size:0.78rem;color:var(--text-muted)">
            <span>${escapeHtml(m.difficulty)} · ${m.est_minutes} min read</span>
            ${m.completed ? `<span class="badge badge-success">✓ Completed</span>` : `<span class="badge badge-muted">Unread</span>`}
          </div>
          <a href="#/materials/${m.id}" class="btn ${m.completed ? 'btn-secondary' : 'btn-primary'} btn-sm btn-block">
            ${m.completed ? 'Review Lesson' : 'Start Reading'} ${icon('arrowRight', 14)}
          </a>
        </div>
      </div>
    `).join('');

    grid.querySelectorAll('.bm-btn').forEach(btn => {
      btn.onclick = async (e) => {
        e.preventDefault();
        const id = Number(btn.dataset.id);
        try {
          const res = await apiFetch(`/api/materials/${id}/toggle-bookmark`, { method: 'POST' });
          const target = matsData.materials.find(x => x.id === id);
          if (target) target.bookmarked = res.bookmarked ? 1 : 0;
          toast(res.bookmarked ? 'Lesson bookmarked!' : 'Bookmark removed', 'info');
          paintList();
        } catch (err) {
          toast(err.message, 'error');
        }
      };
    });
  };

  container.innerHTML = `
    <div class="stack-lg">
      <div class="row-between" style="flex-wrap:wrap;gap:12px">
        <div>
          <h2 style="font-size:1.45rem;font-weight:800">Subject-Wise Learning Materials</h2>
          <p style="color:var(--text-muted);font-size:0.9rem">Structured lessons, worked examples, key takeaways &amp; curated external resources</p>
        </div>
      </div>

      <!-- Subject filter chips -->
      <div class="row-wrap">
        <button class="btn btn-sm subj-chip ${!selectedSubject ? 'btn-primary' : 'btn-secondary'}" data-sid="">All Subjects (${matsData.materials.length})</button>
        ${subjectsData.subjects.map(s => `
          <button class="btn btn-sm subj-chip ${String(selectedSubject) === String(s.id) ? 'btn-primary' : 'btn-secondary'}" data-sid="${s.id}">
            <span class="subject-dot" style="background:${escapeHtml(s.color)}"></span>
            ${escapeHtml(s.name)} (${s.completed_count}/${s.material_count})
          </button>
        `).join('')}
      </div>

      <!-- Search & Filter Bar -->
      <div class="card row-wrap" style="padding:14px 16px">
        <input class="input" id="mat-search" placeholder="Search lessons by title, concept, or subject..." style="flex:1;min-width:220px" />
        <select class="select" id="mat-diff" style="width:auto;min-width:150px">
          <option value="">All Levels</option>
          <option value="Beginner">Beginner</option>
          <option value="Intermediate">Intermediate</option>
          <option value="Advanced">Advanced</option>
        </select>
        <button class="btn btn-secondary btn-sm" id="mat-bm-filter">${icon('bookmark', 14)} Saved Only</button>
      </div>

      <div class="grid-3" id="materials-grid"></div>
    </div>
  `;

  // Reload all materials if subject query narrowed it initially so chips can switch freely
  if (activeSubject) {
    try {
      matsData = await apiFetch('/api/materials');
    } catch { /* ignore */ }
  }

  paintList();

  container.querySelectorAll('.subj-chip').forEach(btn => {
    btn.onclick = () => {
      selectedSubject = btn.dataset.sid;
      container.querySelectorAll('.subj-chip').forEach(b => {
        b.classList.toggle('btn-primary', b.dataset.sid === selectedSubject);
        b.classList.toggle('btn-secondary', b.dataset.sid !== selectedSubject);
      });
      paintList();
    };
  });
  container.querySelector('#mat-search').oninput = (e) => { searchText = e.target.value; paintList(); };
  container.querySelector('#mat-diff').onchange = (e) => { activeDiff = e.target.value; paintList(); };
  container.querySelector('#mat-bm-filter').onclick = (e) => {
    bookmarkedOnly = !bookmarkedOnly;
    e.currentTarget.classList.toggle('btn-primary', bookmarkedOnly);
    e.currentTarget.classList.toggle('btn-secondary', !bookmarkedOnly);
    paintList();
  };
}

export async function renderMaterialReader(container, { id, onXpUpdate }) {
  container.innerHTML = loadingState('Opening lesson...');
  let data;
  try {
    data = await apiFetch(`/api/materials/${id}`);
  } catch (err) {
    container.innerHTML = `<div class="card empty-state"><p>${escapeHtml(err.message)}</p><a href="#/materials" class="btn btn-secondary" style="margin-top:12px">Back to Library</a></div>`;
    return;
  }

  const { material: m, siblings, related_quizzes } = data;

  container.innerHTML = `
    <div class="stack-lg">
      <div class="row-between" style="flex-wrap:wrap;gap:10px">
        <a href="#/materials?subject=${m.subject_id}" class="btn btn-ghost btn-sm">← Back to ${escapeHtml(m.subject_name)}</a>
        <div class="row-wrap">
          <button class="btn btn-secondary btn-sm" id="reader-bm-btn">${icon('bookmark', 14)} ${m.bookmarked ? 'Bookmarked' : 'Bookmark'}</button>
          <button class="btn ${m.completed ? 'btn-success' : 'btn-primary'} btn-sm" id="reader-done-btn">
            ${m.completed ? '✓ Completed' : 'Mark as Complete (+30 XP)'}
          </button>
        </div>
      </div>

      <div class="grid-reader">
        <article class="card stack-md" style="padding:28px 32px">
          <div class="row-wrap">
            <span class="badge" style="background:${escapeHtml(m.subject_color)}1a;color:${escapeHtml(m.subject_color)}">${escapeHtml(m.subject_name)}</span>
            <span class="badge badge-muted">${escapeHtml(m.difficulty)}</span>
            <span class="badge badge-muted">${m.est_minutes} min read</span>
          </div>
          <h1 style="font-size:1.75rem;font-weight:800">${escapeHtml(m.title)}</h1>
          <p style="font-size:1rem;color:var(--text-secondary)">${escapeHtml(m.summary)}</p>
          <hr style="border:none;border-top:1px solid var(--border)" />
          ${renderMarkdown(m.content_markdown)}
          ${m.key_takeaways?.length ? `
            <div style="margin-top:16px;padding:16px 18px;border-radius:14px;background:var(--primary-soft);border:1px solid var(--primary-border)">
              <h4 style="color:var(--primary);margin-bottom:8px">Key Takeaways</h4>
              <ul style="margin:0;padding-left:20px;color:var(--text)">
                ${m.key_takeaways.map(t => `<li style="margin-bottom:4px">${escapeHtml(t)}</li>`).join('')}
              </ul>
            </div>
          ` : ''}
          <div class="row-wrap" style="margin-top:14px;padding-top:16px;border-top:1px solid var(--border)">
            <button class="btn btn-primary" id="reader-ask-ai">${icon('sparkles', 16)} Ask AI Tutor About This Lesson</button>
            ${m.resource_url ? `<a href="${escapeHtml(m.resource_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary">External Reference ↗</a>` : ''}
          </div>
        </article>

        <aside class="stack-md">
          <div class="card stack-sm">
            <h4 style="font-size:0.9rem;text-transform:uppercase;letter-spacing:0.05em;color:var(--text-muted)">In This Subject</h4>
            ${siblings.map(s => `
              <a href="#/materials/${s.id}" class="session-item ${s.id === m.id ? 'active' : ''}" style="font-size:0.86rem;font-weight:600">
                <span>${escapeHtml(s.title)}</span>
              </a>
            `).join('')}
          </div>
          ${related_quizzes.length ? `
            <div class="card stack-sm">
              <h4 style="font-size:0.9rem;text-transform:uppercase;letter-spacing:0.05em;color:var(--text-muted)">Test Yourself</h4>
              ${related_quizzes.map(q => `
                <div class="stack-sm" style="padding:10px;border-radius:10px;background:var(--bg-muted)">
                  <div style="font-weight:700;font-size:0.88rem">${escapeHtml(q.title)}</div>
                  <div style="font-size:0.76rem;color:var(--text-muted)">${escapeHtml(q.difficulty)} · ${q.time_limit_mins} min</div>
                  <a href="#/quiz/${q.id}" class="btn btn-primary btn-sm">Start Quiz</a>
                </div>
              `).join('')}
            </div>
          ` : ''}
        </aside>
      </div>
    </div>
  `;

  container.querySelector('#reader-bm-btn').onclick = async (e) => {
    try {
      const res = await apiFetch(`/api/materials/${m.id}/toggle-bookmark`, { method: 'POST' });
      m.bookmarked = res.bookmarked ? 1 : 0;
      e.currentTarget.innerHTML = `${icon('bookmark', 14)} ${m.bookmarked ? 'Bookmarked' : 'Bookmark'}`;
      toast(res.bookmarked ? 'Saved to bookmarks!' : 'Bookmark removed', 'info');
    } catch (err) { toast(err.message, 'error'); }
  };

  container.querySelector('#reader-done-btn').onclick = async (e) => {
    try {
      const res = await apiFetch(`/api/materials/${m.id}/toggle-complete`, { method: 'POST' });
      m.completed = res.completed ? 1 : 0;
      e.currentTarget.className = `btn ${m.completed ? 'btn-success' : 'btn-primary'} btn-sm`;
      e.currentTarget.textContent = m.completed ? '✓ Completed' : 'Mark as Complete (+30 XP)';
      if (res.xp_points !== undefined) onXpUpdate?.(res.xp_points);
      toast(res.completed ? `Lesson completed! +${res.xp_awarded} XP` : 'Marked as incomplete', 'success');
    } catch (err) { toast(err.message, 'error'); }
  };

  container.querySelector('#reader-ask-ai').onclick = () => {
    sessionStorage.setItem('studyai_pending_prompt', `Explain "${m.title}" in ${m.subject_name} simply and give me a quick practice question.`);
    window.location.hash = '#/tutor';
  };
}
