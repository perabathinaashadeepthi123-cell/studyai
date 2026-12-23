// Admin Dashboard — Platform Analytics, Users, Subjects, Materials, Quizzes, Questions & Logs
import { apiFetch } from '../api.js';
import { renderBarChart } from '../charts.js';
import { escapeHtml, formatDate, icon, initials, loadingState, openModal, toast } from '../ui.js';

export async function renderAdmin(container) {
  let activeTab = 'overview';

  const loadTab = async (tab) => {
    activeTab = tab;
    container.querySelectorAll('.admin-tab').forEach(t => t.classList.toggle('active', t.dataset.tab === tab));
    const body = container.querySelector('#admin-tab-body');
    body.innerHTML = loadingState('Loading admin data...');
    try {
      if (tab === 'overview') await paintOverview(body);
      else if (tab === 'users') await paintUsers(body);
      else if (tab === 'subjects') await paintSubjects(body);
      else if (tab === 'materials') await paintMaterials(body);
      else if (tab === 'quizzes') await paintQuizzes(body);
      else if (tab === 'doubts') await paintDoubts(body);
    } catch (err) {
      body.innerHTML = `<div class="card empty-state">${escapeHtml(err.message)}</div>`;
    }
  };

  container.innerHTML = `
    <div class="stack-lg">
      <div class="row-between" style="flex-wrap:wrap;gap:12px">
        <div>
          <span class="badge badge-primary" style="margin-bottom:6px">${icon('shield', 12)} Administrator Console</span>
          <h2 style="font-size:1.5rem;font-weight:800">StudyAI Admin Dashboard</h2>
          <p style="color:var(--text-muted);font-size:0.9rem">Monitor platform analytics and manage students, courses, assessments &amp; AI logs</p>
        </div>
      </div>

      <div class="tabs">
        <button class="tab admin-tab active" data-tab="overview">Overview</button>
        <button class="tab admin-tab" data-tab="users">Students &amp; Users</button>
        <button class="tab admin-tab" data-tab="subjects">Subjects</button>
        <button class="tab admin-tab" data-tab="materials">Materials</button>
        <button class="tab admin-tab" data-tab="quizzes">Quizzes &amp; Qs</button>
        <button class="tab admin-tab" data-tab="doubts">AI Doubt Logs</button>
      </div>

      <div id="admin-tab-body"></div>
    </div>
  `;

  container.querySelectorAll('.admin-tab').forEach(btn => {
    btn.onclick = () => loadTab(btn.dataset.tab);
  });

  const paintOverview = async (body) => {
    const data = await apiFetch('/api/admin/overview');
    const k = data.kpis;
    body.innerHTML = `
      <div class="stack-lg">
        <div class="grid-4">
          <div class="card kpi-card"><div class="kpi-label">Registered Students</div><div class="kpi-value">${k.students}</div><div class="kpi-sub">${k.admins} admin account(s)</div></div>
          <div class="card kpi-card"><div class="kpi-label">Content Library</div><div class="kpi-value">${k.materials}</div><div class="kpi-sub">${k.subjects} subjects · ${k.quizzes} quizzes</div></div>
          <div class="card kpi-card"><div class="kpi-label">Quiz Attempts</div><div class="kpi-value">${k.attempts}</div><div class="kpi-sub">${k.avg_score}% avg · ${k.pass_rate}% pass rate</div></div>
          <div class="card kpi-card"><div class="kpi-label">AI Doubts Solved</div><div class="kpi-value">${k.doubts_asked}</div><div class="kpi-sub">${k.ai_helpful_rate}% helpful rating</div></div>
        </div>
        <div class="grid-2">
          <div class="card stack-sm">
            <h3 style="font-size:1.08rem">Average Score by Subject</h3>
            ${renderBarChart(data.subject_performance, 'avg_score', 'name', 220)}
          </div>
          <div class="card stack-sm">
            <h3 style="font-size:1.08rem">Recent Student Attempts</h3>
            <div class="table-wrap">
              <table class="table">
                <thead><tr><th>Student</th><th>Quiz</th><th>Score</th><th>Status</th></tr></thead>
                <tbody>
                  ${data.recent_attempts.map(a => `
                    <tr>
                      <td><div style="font-weight:600">${escapeHtml(a.student_name)}</div><div style="font-size:0.72rem;color:var(--text-muted)">${formatDate(a.created_at)}</div></td>
                      <td style="font-size:0.84rem">${escapeHtml(a.quiz_title)}</td>
                      <td style="font-weight:800">${a.score_pct}%</td>
                      <td><span class="badge ${a.passed ? 'badge-success' : 'badge-danger'}">${a.passed ? 'Pass' : 'Fail'}</span></td>
                    </tr>`).join('')}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>`;
  };

  const paintUsers = async (body) => {
    const data = await apiFetch('/api/admin/users');
    body.innerHTML = `
      <div class="card stack-md">
        <div class="row-between"><h3 style="font-size:1.1rem">All Platform Accounts (${data.users.length})</h3></div>
        <div class="table-wrap">
          <table class="table">
            <thead><tr><th>User</th><th>Role</th><th>Progress</th><th>XP / Streak</th><th>Actions</th></tr></thead>
            <tbody>
              ${data.users.map(u => `
                <tr>
                  <td>
                    <div class="row">
                      <div class="avatar" style="width:32px;height:32px;font-size:0.75rem;background:${escapeHtml(u.avatar_color)}">${initials(u.name)}</div>
                      <div>
                        <div style="font-weight:700">${escapeHtml(u.name)}</div>
                        <div style="font-size:0.75rem;color:var(--text-muted)">${escapeHtml(u.email)}</div>
                      </div>
                    </div>
                  </td>
                  <td><span class="badge ${u.role === 'admin' ? 'badge-primary' : 'badge-muted'}" style="text-transform:capitalize">${u.role}</span></td>
                  <td style="font-size:0.82rem">${u.lessons_done} lessons · ${u.attempts_count} quizzes (${u.avg_score}%)</td>
                  <td style="font-size:0.82rem;font-weight:600">${u.xp_points} XP · ${u.streak_days}d</td>
                  <td>
                    <div class="row" style="gap:6px">
                      <button class="btn btn-secondary btn-sm role-btn" data-id="${u.id}" data-role="${u.role === 'admin' ? 'student' : 'admin'}">
                        Make ${u.role === 'admin' ? 'Student' : 'Admin'}
                      </button>
                      <button class="btn btn-danger btn-sm del-user-btn" data-id="${u.id}">${icon('trash', 13)}</button>
                    </div>
                  </td>
                </tr>`).join('')}
            </tbody>
          </table>
        </div>
      </div>`;

    body.querySelectorAll('.role-btn').forEach(btn => {
      btn.onclick = async () => {
        try {
          await apiFetch(`/api/admin/users/${btn.dataset.id}/role`, { method: 'PUT', body: { role: btn.dataset.role } });
          toast('User role updated', 'success');
          paintUsers(body);
        } catch (err) { toast(err.message, 'error'); }
      };
    });
    body.querySelectorAll('.del-user-btn').forEach(btn => {
      btn.onclick = async () => {
        if (!confirm('Delete this user account and all associated records?')) return;
        try {
          await apiFetch(`/api/admin/users/${btn.dataset.id}`, { method: 'DELETE' });
          toast('User removed', 'info');
          paintUsers(body);
        } catch (err) { toast(err.message, 'error'); }
      };
    });
  };

  const paintSubjects = async (body) => {
    const data = await apiFetch('/api/subjects');
    body.innerHTML = `
      <div class="stack-md">
        <div class="row-between">
          <h3 style="font-size:1.1rem">Subjects (${data.subjects.length})</h3>
          <button class="btn btn-primary btn-sm" id="add-subj-btn">${icon('plus', 15)} Add Subject</button>
        </div>
        <div class="grid-3">
          ${data.subjects.map(s => `
            <div class="card stack-sm">
              <div class="row-between">
                <span class="badge" style="background:${escapeHtml(s.color)}1f;color:${escapeHtml(s.color)}">${escapeHtml(s.difficulty)}</span>
                <button class="btn btn-danger btn-sm del-subj-btn" data-id="${s.id}">${icon('trash', 13)}</button>
              </div>
              <h4 style="font-size:1.05rem">${escapeHtml(s.name)}</h4>
              <p style="font-size:0.84rem;color:var(--text-secondary)">${escapeHtml(s.description)}</p>
              <div style="font-size:0.78rem;color:var(--text-muted)">${s.material_count} lessons · ${s.quiz_count} quizzes</div>
            </div>`).join('')}
        </div>
      </div>`;

    body.querySelector('#add-subj-btn').onclick = () => {
      openModal('Add New Subject', `
        <form id="subj-form" class="stack-md">
          <div class="field"><label>Subject Name</label><input class="input" id="sf-name" required placeholder="e.g. Web Development" /></div>
          <div class="field"><label>Description</label><textarea class="textarea" id="sf-desc" required placeholder="Brief course overview..."></textarea></div>
          <div class="grid-2">
            <div class="field"><label>Difficulty</label><select class="select" id="sf-diff"><option>Beginner</option><option selected>Intermediate</option><option>Advanced</option></select></div>
            <div class="field"><label>Accent Color</label><input class="input" id="sf-color" type="color" value="#6366f1" style="height:42px;padding:4px" /></div>
          </div>
          <button class="btn btn-primary" type="submit">Create Subject</button>
        </form>`, (el, close) => {
        el.querySelector('#subj-form').onsubmit = async (e) => {
          e.preventDefault();
          try {
            await apiFetch('/api/admin/subjects', {
              method: 'POST',
              body: {
                name: el.querySelector('#sf-name').value.trim(),
                description: el.querySelector('#sf-desc').value.trim(),
                difficulty: el.querySelector('#sf-diff').value,
                color: el.querySelector('#sf-color').value,
              },
            });
            close();
            toast('Subject created!', 'success');
            paintSubjects(body);
          } catch (err) { toast(err.message, 'error'); }
        };
      });
    };
    body.querySelectorAll('.del-subj-btn').forEach(btn => {
      btn.onclick = async () => {
        if (!confirm('Delete this subject and all its materials/quizzes?')) return;
        try {
          await apiFetch(`/api/admin/subjects/${btn.dataset.id}`, { method: 'DELETE' });
          toast('Subject deleted', 'info');
          paintSubjects(body);
        } catch (err) { toast(err.message, 'error'); }
      };
    });
  };

  const paintMaterials = async (body) => {
    const [matsData, subjData] = await Promise.all([apiFetch('/api/materials'), apiFetch('/api/subjects')]);
    body.innerHTML = `
      <div class="card stack-md">
        <div class="row-between">
          <h3 style="font-size:1.1rem">Learning Materials (${matsData.materials.length})</h3>
          <button class="btn btn-primary btn-sm" id="add-mat-btn">${icon('plus', 15)} Publish Lesson</button>
        </div>
        <div class="table-wrap">
          <table class="table">
            <thead><tr><th>Title</th><th>Subject</th><th>Level</th><th>Duration</th><th>Action</th></tr></thead>
            <tbody>
              ${matsData.materials.map(m => `
                <tr>
                  <td style="font-weight:700">${escapeHtml(m.title)}</td>
                  <td><span class="badge badge-muted">${escapeHtml(m.subject_name)}</span></td>
                  <td>${escapeHtml(m.difficulty)}</td>
                  <td>${m.est_minutes} min</td>
                  <td><button class="btn btn-danger btn-sm del-mat-btn" data-id="${m.id}">${icon('trash', 13)}</button></td>
                </tr>`).join('')}
            </tbody>
          </table>
        </div>
      </div>`;

    body.querySelector('#add-mat-btn').onclick = () => {
      openModal('Publish New Learning Material', `
        <form id="mat-form" class="stack-md">
          <div class="field"><label>Subject</label><select class="select" id="mf-subj">${subjData.subjects.map(s => `<option value="${s.id}">${escapeHtml(s.name)}</option>`).join('')}</select></div>
          <div class="field"><label>Lesson Title</label><input class="input" id="mf-title" required placeholder="e.g. Dynamic Programming Patterns" /></div>
          <div class="field"><label>Summary</label><input class="input" id="mf-summary" required placeholder="One-line takeaway for students" /></div>
          <div class="grid-2">
            <div class="field"><label>Difficulty</label><select class="select" id="mf-diff"><option>Beginner</option><option selected>Intermediate</option><option>Advanced</option></select></div>
            <div class="field"><label>Estimated Minutes</label><input class="input" id="mf-mins" type="number" min="3" value="15" /></div>
          </div>
          <div class="field"><label>Content (Markdown supported)</label><textarea class="textarea" id="mf-content" required placeholder="### Key Concept&#10;Write your lesson content here..."></textarea></div>
          <div class="field"><label>Key Takeaways (one per line)</label><textarea class="textarea" id="mf-takeaways" style="min-height:64px" placeholder="Point 1&#10;Point 2"></textarea></div>
          <button class="btn btn-primary" type="submit">Publish Lesson</button>
        </form>`, (el, close) => {
        el.querySelector('#mat-form').onsubmit = async (e) => {
          e.preventDefault();
          try {
            await apiFetch('/api/admin/materials', {
              method: 'POST',
              body: {
                subject_id: Number(el.querySelector('#mf-subj').value),
                title: el.querySelector('#mf-title').value.trim(),
                summary: el.querySelector('#mf-summary').value.trim(),
                difficulty: el.querySelector('#mf-diff').value,
                est_minutes: Number(el.querySelector('#mf-mins').value),
                content_markdown: el.querySelector('#mf-content').value,
                key_takeaways: el.querySelector('#mf-takeaways').value,
              },
            });
            close();
            toast('Lesson published!', 'success');
            paintMaterials(body);
          } catch (err) { toast(err.message, 'error'); }
        };
      });
    };
    body.querySelectorAll('.del-mat-btn').forEach(btn => {
      btn.onclick = async () => {
        if (!confirm('Delete this lesson?')) return;
        try {
          await apiFetch(`/api/admin/materials/${btn.dataset.id}`, { method: 'DELETE' });
          toast('Lesson deleted', 'info');
          paintMaterials(body);
        } catch (err) { toast(err.message, 'error'); }
      };
    });
  };

  const paintQuizzes = async (body) => {
    const [qzData, subjData] = await Promise.all([apiFetch('/api/quizzes'), apiFetch('/api/subjects')]);
    body.innerHTML = `
      <div class="card stack-md">
        <div class="row-between">
          <h3 style="font-size:1.1rem">Quizzes &amp; Question Bank (${qzData.quizzes.length})</h3>
          <button class="btn btn-primary btn-sm" id="add-qz-btn">${icon('plus', 15)} Create Quiz</button>
        </div>
        <div class="table-wrap">
          <table class="table">
            <thead><tr><th>Quiz Title</th><th>Subject</th><th>Questions</th><th>Timer</th><th>Actions</th></tr></thead>
            <tbody>
              ${qzData.quizzes.map(q => `
                <tr>
                  <td style="font-weight:700">${escapeHtml(q.title)}</td>
                  <td><span class="badge badge-muted">${escapeHtml(q.subject_name)}</span></td>
                  <td><strong>${q.question_count}</strong> Qs</td>
                  <td>${q.time_limit_mins} min · Pass ${q.passing_score}%</td>
                  <td>
                    <div class="row" style="gap:6px">
                      <button class="btn btn-secondary btn-sm add-q-btn" data-id="${q.id}" data-title="${escapeHtml(q.title)}">+ Question</button>
                      <button class="btn btn-danger btn-sm del-qz-btn" data-id="${q.id}">${icon('trash', 13)}</button>
                    </div>
                  </td>
                </tr>`).join('')}
            </tbody>
          </table>
        </div>
      </div>`;

    body.querySelector('#add-qz-btn').onclick = () => {
      openModal('Create New Quiz', `
        <form id="qz-form" class="stack-md">
          <div class="field"><label>Subject</label><select class="select" id="qf-subj">${subjData.subjects.map(s => `<option value="${s.id}">${escapeHtml(s.name)}</option>`).join('')}</select></div>
          <div class="field"><label>Quiz Title</label><input class="input" id="qf-title" required placeholder="e.g. Sorting Algorithms Quiz" /></div>
          <div class="field"><label>Description</label><input class="input" id="qf-desc" required placeholder="Short assessment overview" /></div>
          <div class="grid-3">
            <div class="field"><label>Difficulty</label><select class="select" id="qf-diff"><option>Beginner</option><option selected>Intermediate</option><option>Advanced</option></select></div>
            <div class="field"><label>Time (mins)</label><input class="input" id="qf-time" type="number" min="1" value="8" /></div>
            <div class="field"><label>Pass %</label><input class="input" id="qf-pass" type="number" min="10" max="100" value="70" /></div>
          </div>
          <button class="btn btn-primary" type="submit">Create Quiz</button>
        </form>`, (el, close) => {
        el.querySelector('#qz-form').onsubmit = async (e) => {
          e.preventDefault();
          try {
            await apiFetch('/api/admin/quizzes', {
              method: 'POST',
              body: {
                subject_id: Number(el.querySelector('#qf-subj').value),
                title: el.querySelector('#qf-title').value.trim(),
                description: el.querySelector('#qf-desc').value.trim(),
                difficulty: el.querySelector('#qf-diff').value,
                time_limit_mins: Number(el.querySelector('#qf-time').value),
                passing_score: Number(el.querySelector('#qf-pass').value),
              },
            });
            close();
            toast('Quiz created! Add questions using "+ Question".', 'success');
            paintQuizzes(body);
          } catch (err) { toast(err.message, 'error'); }
        };
      });
    };
    body.querySelectorAll('.add-q-btn').forEach(btn => {
      btn.onclick = () => {
        const qid = btn.dataset.id;
        openModal(`Add Question → ${btn.dataset.title}`, `
          <form id="qadd-form" class="stack-md">
            <div class="field"><label>Question Prompt</label><textarea class="textarea" id="qa-prompt" required style="min-height:70px"></textarea></div>
            <div class="grid-2">
              <div class="field"><label>Option A</label><input class="input" id="qa-o0" required /></div>
              <div class="field"><label>Option B</label><input class="input" id="qa-o1" required /></div>
              <div class="field"><label>Option C</label><input class="input" id="qa-o2" required /></div>
              <div class="field"><label>Option D</label><input class="input" id="qa-o3" required /></div>
            </div>
            <div class="grid-2">
              <div class="field"><label>Correct Answer</label><select class="select" id="qa-correct"><option value="0">Option A</option><option value="1">Option B</option><option value="2">Option C</option><option value="3">Option D</option></select></div>
              <div class="field"><label>Topic Tag</label><input class="input" id="qa-tag" value="General" /></div>
            </div>
            <div class="field"><label>Explanation</label><input class="input" id="qa-exp" placeholder="Why this answer is correct..." /></div>
            <button class="btn btn-primary" type="submit">Add Question</button>
          </form>`, (el, close) => {
          el.querySelector('#qadd-form').onsubmit = async (e) => {
            e.preventDefault();
            try {
              await apiFetch(`/api/admin/quizzes/${qid}/questions`, {
                method: 'POST',
                body: {
                  prompt: el.querySelector('#qa-prompt').value.trim(),
                  options: [0, 1, 2, 3].map(i => el.querySelector(`#qa-o${i}`).value.trim()),
                  correct_index: Number(el.querySelector('#qa-correct').value),
                  topic_tag: el.querySelector('#qa-tag').value.trim() || 'General',
                  explanation: el.querySelector('#qa-exp').value.trim(),
                },
              });
              close();
              toast('Question added to quiz!', 'success');
              paintQuizzes(body);
            } catch (err) { toast(err.message, 'error'); }
          };
        });
      };
    });
    body.querySelectorAll('.del-qz-btn').forEach(btn => {
      btn.onclick = async () => {
        if (!confirm('Delete this quiz and all its questions?')) return;
        try {
          await apiFetch(`/api/admin/quizzes/${btn.dataset.id}`, { method: 'DELETE' });
          toast('Quiz deleted', 'info');
          paintQuizzes(body);
        } catch (err) { toast(err.message, 'error'); }
      };
    });
  };

  const paintDoubts = async (body) => {
    const data = await apiFetch('/api/admin/doubts');
    body.innerHTML = `
      <div class="card stack-md">
        <h3 style="font-size:1.1rem">Student AI Doubt Logs (${data.doubts.length})</h3>
        <div class="table-wrap">
          <table class="table">
            <thead><tr><th>Student</th><th>Question</th><th>Engine</th><th>Rating</th><th>Date</th></tr></thead>
            <tbody>
              ${data.doubts.map(d => `
                <tr>
                  <td style="font-weight:600">${escapeHtml(d.student_name)}</td>
                  <td style="max-width:380px">${escapeHtml(d.content)}</td>
                  <td><span class="badge badge-info">${escapeHtml(d.engine_source || 'studyai')}</span></td>
                  <td>${d.helpful === 1 ? '<span class="badge badge-success">👍 Helpful</span>' : d.helpful === 0 ? '<span class="badge badge-danger">👎 Needs review</span>' : '<span style="color:var(--text-muted);font-size:0.8rem">—</span>'}</td>
                  <td style="font-size:0.8rem;color:var(--text-muted)">${formatDate(d.created_at)}</td>
                </tr>`).join('')}
            </tbody>
          </table>
        </div>
      </div>`;
  };

  loadTab(activeTab);
}
