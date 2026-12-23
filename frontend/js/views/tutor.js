// AI-Powered Doubt Solving Workspace — Multi-Session Chat + Quick Prompts + Feedback
import { apiFetch } from '../api.js';
import { escapeHtml, icon, loadingState, renderMarkdown, toast } from '../ui.js';

const STARTER_PROMPTS = [
  'Explain binary search with Python code and Big-O complexity',
  'Differentiate f(x) = 3x⁴ - 5x² + 7 using the power rule',
  'What is overfitting vs underfitting in machine learning?',
  'Explain INNER JOIN vs LEFT JOIN in SQL with an example',
  'Calculate (24 + 16) * 5 - 12 / 3',
  'Why don’t Newton’s Third Law action-reaction forces cancel?',
];

export async function renderTutor(container, { onXpUpdate }) {
  container.innerHTML = loadingState('Loading AI Tutor workspace...');
  let sessions = [];
  let subjects = [];
  let activeSessionId = null;
  let messages = [];
  let selectedSubject = '';
  let sending = false;

  try {
    const [sessRes, subjRes] = await Promise.all([
      apiFetch('/api/doubts/sessions'),
      apiFetch('/api/subjects'),
    ]);
    sessions = sessRes.sessions || [];
    subjects = subjRes.subjects || [];
    if (sessions.length && !sessionStorage.getItem('studyai_pending_prompt')) {
      activeSessionId = sessions[0].id;
      const detail = await apiFetch(`/api/doubts/sessions/${activeSessionId}`);
      messages = detail.messages || [];
    }
  } catch (err) {
    container.innerHTML = `<div class="card empty-state">${escapeHtml(err.message)}</div>`;
    return;
  }

  const paintShell = () => {
    container.innerHTML = `
      <div class="tutor-layout">
        <!-- Sessions Sidebar -->
        <aside class="card stack-sm" style="display:flex;flex-direction:column;overflow:hidden;padding:14px">
          <button class="btn btn-primary btn-block" id="new-chat-btn">${icon('plus', 16)} New Doubt Chat</button>
          <div class="field" style="margin-top:4px">
            <label for="tutor-subject" style="font-size:0.74rem">Context Subject (Optional)</label>
            <select class="select" id="tutor-subject" style="padding:7px 10px;font-size:0.84rem">
              <option value="">All Subjects (Auto-detect)</option>
              ${subjects.map(s => `<option value="${s.id}" ${String(selectedSubject) === String(s.id) ? 'selected' : ''}>${escapeHtml(s.name)}</option>`).join('')}
            </select>
          </div>
          <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:var(--text-muted);padding:8px 4px 2px">Recent Chats</div>
          <div id="session-list" class="stack-sm" style="flex:1;overflow-y:auto"></div>
        </aside>

        <!-- Chat Panel -->
        <section class="chat-panel">
          <div class="row-between" style="padding:14px 18px;border-bottom:1px solid var(--border)">
            <div class="row">
              <div class="brand-mark" style="width:34px;height:34px;border-radius:10px">${icon('sparkles', 17)}</div>
              <div>
                <div style="font-weight:800;font-size:0.98rem">StudyAI Tutor</div>
                <div style="font-size:0.74rem;color:var(--text-muted)">Hybrid Reasoning · Lesson-Grounded RAG · Math Solver</div>
              </div>
            </div>
            <span class="badge badge-success">● Online 24/7</span>
          </div>

          <div class="chat-messages" id="chat-messages"></div>

          <form class="chat-composer" id="chat-form">
            <textarea class="textarea" id="chat-input" rows="2" placeholder="Ask any concept doubt, formula derivation, code bug, or math problem... (Enter to send)"
                      style="min-height:48px;max-height:140px;flex:1"></textarea>
            <button type="submit" class="btn btn-primary" id="chat-send-btn" style="height:48px;padding:0 18px">
              ${icon('send', 16)} Send
            </button>
          </form>
        </section>
      </div>
    `;

    container.querySelector('#new-chat-btn').onclick = () => {
      activeSessionId = null;
      messages = [];
      paintSessions();
      paintMessages();
      container.querySelector('#chat-input').focus();
    };
    container.querySelector('#tutor-subject').onchange = (e) => { selectedSubject = e.target.value; };

    const input = container.querySelector('#chat-input');
    input.onkeydown = (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        container.querySelector('#chat-form').requestSubmit();
      }
    };
    container.querySelector('#chat-form').onsubmit = async (e) => {
      e.preventDefault();
      const q = input.value.trim();
      if (!q || sending) return;
      input.value = '';
      await sendQuestion(q);
    };

    paintSessions();
    paintMessages();
  };

  const paintSessions = () => {
    const list = container.querySelector('#session-list');
    if (!list) return;
    if (!sessions.length) {
      list.innerHTML = `<div style="font-size:0.8rem;color:var(--text-muted);padding:8px">Your solved doubts will appear here.</div>`;
      return;
    }
    list.innerHTML = sessions.map(s => `
      <div class="session-item ${s.id === activeSessionId ? 'active' : ''}" data-sid="${s.id}">
        <div style="min-width:0;flex:1">
          <div style="font-size:0.84rem;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${escapeHtml(s.title)}</div>
          <div style="font-size:0.7rem;color:var(--text-muted)">${s.message_count || 0} msgs</div>
        </div>
        <button class="icon-btn del-sess-btn" data-sid="${s.id}" style="width:26px;height:26px;border:none;background:transparent" title="Delete chat">
          ${icon('trash', 13)}
        </button>
      </div>
    `).join('');

    list.querySelectorAll('.session-item').forEach(el => {
      el.onclick = async (e) => {
        if (e.target.closest('.del-sess-btn')) return;
        activeSessionId = Number(el.dataset.sid);
        try {
          const detail = await apiFetch(`/api/doubts/sessions/${activeSessionId}`);
          messages = detail.messages || [];
          paintSessions();
          paintMessages();
        } catch (err) { toast(err.message, 'error'); }
      };
    });
    list.querySelectorAll('.del-sess-btn').forEach(btn => {
      btn.onclick = async (e) => {
        e.stopPropagation();
        const sid = Number(btn.dataset.sid);
        try {
          await apiFetch(`/api/doubts/sessions/${sid}`, { method: 'DELETE' });
          sessions = sessions.filter(x => x.id !== sid);
          if (activeSessionId === sid) { activeSessionId = null; messages = []; }
          toast('Chat deleted', 'info');
          paintSessions();
          paintMessages();
        } catch (err) { toast(err.message, 'error'); }
      };
    });
  };

  const paintMessages = () => {
    const box = container.querySelector('#chat-messages');
    if (!box) return;
    if (!messages.length && !sending) {
      box.innerHTML = `
        <div class="empty-state stack-md" style="margin:auto;max-width:580px">
          <div class="brand-mark" style="width:52px;height:52px;border-radius:16px;margin:0 auto">${icon('sparkles', 26)}</div>
          <div>
            <h3 style="font-size:1.25rem;font-weight:800">What would you like to understand today?</h3>
            <p style="font-size:0.88rem;color:var(--text-muted);margin-top:4px">
              Ask any question from Calculus, Algorithms, Python, SQL, Physics, ML, Chemistry, or Biology — and earn +15 XP per solved doubt!
            </p>
          </div>
          <div class="row-wrap" style="justify-content:center;gap:8px">
            ${STARTER_PROMPTS.map(p => `<button type="button" class="followup-chip starter-btn" data-q="${escapeHtml(p)}">${escapeHtml(p)}</button>`).join('')}
          </div>
        </div>`;
      box.querySelectorAll('.starter-btn').forEach(btn => {
        btn.onclick = () => sendQuestion(btn.dataset.q);
      });
      return;
    }

    box.innerHTML = messages.map(m => {
      if (m.sender === 'student') {
        return `<div class="chat-bubble student">${escapeHtml(m.content)}</div>`;
      }
      return `
        <div class="chat-bubble ai stack-sm">
          <div class="row-between" style="font-size:0.72rem;color:var(--text-muted)">
            <span style="font-weight:700;color:var(--primary)">✦ StudyAI Tutor ${m.topic_tag ? `· ${escapeHtml(m.topic_tag)}` : ''}</span>
            <span>${escapeHtml(m.engine_source || 'studyai')}</span>
          </div>
          ${renderMarkdown(m.content)}
          <div class="row-between" style="flex-wrap:wrap;gap:8px;padding-top:6px;border-top:1px solid var(--border)">
            <div class="row-wrap" style="gap:6px">
              ${(m.followups || []).map(f => `<button type="button" class="followup-chip fup-btn" data-q="${escapeHtml(f)}">${escapeHtml(f)}</button>`).join('')}
            </div>
            <div class="row" style="gap:4px">
              <button class="btn btn-sm ${m.helpful === 1 ? 'btn-success' : 'btn-ghost'} fb-btn" data-id="${m.id}" data-val="1" title="Helpful">👍</button>
              <button class="btn btn-sm ${m.helpful === 0 ? 'btn-danger' : 'btn-ghost'} fb-btn" data-id="${m.id}" data-val="0" title="Needs improvement">👎</button>
            </div>
          </div>
        </div>`;
    }).join('') + (sending ? `
      <div class="chat-bubble ai">
        <div class="typing-dots"><span></span><span></span><span></span></div>
      </div>` : '');

    box.scrollTop = box.scrollHeight;

    box.querySelectorAll('.fup-btn').forEach(btn => {
      btn.onclick = () => sendQuestion(btn.dataset.q);
    });
    box.querySelectorAll('.fb-btn').forEach(btn => {
      btn.onclick = async () => {
        const mid = Number(btn.dataset.id);
        const helpful = btn.dataset.val === '1';
        try {
          await apiFetch(`/api/doubts/messages/${mid}/feedback`, { method: 'POST', body: { helpful } });
          const target = messages.find(x => x.id === mid);
          if (target) target.helpful = helpful ? 1 : 0;
          toast('Thanks for your feedback!', 'success');
          paintMessages();
        } catch (err) { toast(err.message, 'error'); }
      };
    });
  };

  const sendQuestion = async (question) => {
    sending = true;
    messages.push({ sender: 'student', content: question });
    paintMessages();
    try {
      const res = await apiFetch('/api/doubts/ask', {
        method: 'POST',
        body: {
          question,
          session_id: activeSessionId,
          subject_id: selectedSubject || null,
        },
      });
      // Replace optimistic last message with persisted student + AI messages
      messages.pop();
      messages.push(res.student_message, res.ai_message);
      activeSessionId = res.session_id;
      if (res.xp_points !== undefined) onXpUpdate?.(res.xp_points);
      const sessRes = await apiFetch('/api/doubts/sessions');
      sessions = sessRes.sessions || [];
      paintSessions();
    } catch (err) {
      messages.pop();
      toast(err.message, 'error');
    } finally {
      sending = false;
      paintMessages();
    }
  };

  paintShell();

  // Auto-send pending prompt if routed from Dashboard / Lesson Reader
  const pending = sessionStorage.getItem('studyai_pending_prompt');
  if (pending) {
    sessionStorage.removeItem('studyai_pending_prompt');
    await sendQuestion(pending);
  }
}
