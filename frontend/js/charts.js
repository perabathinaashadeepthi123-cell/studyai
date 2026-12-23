// Crisp Dependency-Free SVG Charts for StudyAI Analytics
import { escapeHtml } from './ui.js';

export function renderProgressRing(pct, color = '#6366f1', size = 84, stroke = 8) {
  const clamped = Math.max(0, Math.min(100, Number(pct) || 0));
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ - (clamped / 100) * circ;
  return `
    <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" style="transform:rotate(-90deg)">
      <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="var(--bg-muted)" stroke-width="${stroke}" />
      <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="${escapeHtml(color)}"
              stroke-width="${stroke}" stroke-linecap="round"
              stroke-dasharray="${circ.toFixed(2)}" stroke-dashoffset="${offset.toFixed(2)}"
              style="transition:stroke-dashoffset 600ms ease" />
      <text x="50%" y="50%" text-anchor="middle" dy=".35em"
            style="transform:rotate(90deg);transform-origin:center;fill:var(--text);font-size:${Math.round(size*0.23)}px;font-weight:800">
        ${Math.round(clamped)}%
      </text>
    </svg>`;
}

export function renderLineChart(points, height = 220) {
  if (!points || points.length === 0) {
    return `<div class="empty-state" style="padding:28px">Complete your first quiz to see your score trend chart.</div>`;
  }
  const w = 620;
  const padL = 42, padR = 20, padT = 20, padB = 34;
  const plotW = w - padL - padR;
  const plotH = height - padT - padB;
  const xStep = points.length > 1 ? plotW / (points.length - 1) : 0;

  const coords = points.map((p, i) => {
    const x = padL + (points.length > 1 ? i * xStep : plotW / 2);
    const y = padT + plotH - (Math.max(0, Math.min(100, p.score_pct)) / 100) * plotH;
    return { x, y, ...p };
  });

  const linePath = coords.map((c, i) => `${i === 0 ? 'M' : 'L'}${c.x.toFixed(1)},${c.y.toFixed(1)}`).join(' ');
  const areaPath = coords.length > 1
    ? `${linePath} L${coords[coords.length - 1].x.toFixed(1)},${(padT + plotH).toFixed(1)} L${coords[0].x.toFixed(1)},${(padT + plotH).toFixed(1)} Z`
    : '';

  const gridLines = [0, 25, 50, 75, 100].map(val => {
    const y = padT + plotH - (val / 100) * plotH;
    return `
      <line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="var(--border)" stroke-dasharray="${val === 0 ? '' : '4 4'}" />
      <text x="${padL - 8}" y="${y + 4}" text-anchor="end" fill="var(--text-muted)" font-size="11">${val}%</text>`;
  }).join('');

  const dots = coords.map(c => `
    <g>
      <circle cx="${c.x}" cy="${c.y}" r="5" fill="${c.passed ? '#10b981' : '#f43f5e'}" stroke="var(--bg-elevated)" stroke-width="2">
        <title>${escapeHtml(c.quiz_title)} — ${c.score_pct}% (${c.date})</title>
      </circle>
      <text x="${c.x}" y="${height - 10}" text-anchor="middle" fill="var(--text-muted)" font-size="10">${escapeHtml(c.date.slice(5))}</text>
    </g>`).join('');

  return `
    <svg viewBox="0 0 ${w} ${height}" style="width:100%;height:auto;display:block">
      <defs>
        <linearGradient id="scoreAreaGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#6366f1" stop-opacity="0.32" />
          <stop offset="100%" stop-color="#6366f1" stop-opacity="0.02" />
        </linearGradient>
      </defs>
      ${gridLines}
      ${areaPath ? `<path d="${areaPath}" fill="url(#scoreAreaGrad)" />` : ''}
      ${coords.length > 1 ? `<path d="${linePath}" fill="none" stroke="#5b5ef4" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />` : ''}
      ${dots}
    </svg>`;
}

export function renderBarChart(items, valueKey = 'avg_score', labelKey = 'name', height = 210) {
  if (!items || items.length === 0) {
    return `<div class="empty-state">No data available yet.</div>`;
  }
  const maxVal = Math.max(100, ...items.map(i => Number(i[valueKey]) || 0));
  return `
    <div style="display:flex;align-items:flex-end;gap:12px;height:${height}px;padding-top:16px">
      ${items.map(item => {
        const val = Number(item[valueKey]) || 0;
        const pct = Math.max(4, Math.round((val / maxVal) * 100));
        const color = item.color || '#6366f1';
        const shortName = String(item[labelKey] || '').split(' ')[0];
        return `
          <div style="flex:1;display:flex;flex-direction:column;align-items:center;height:100%;justify-content:flex-end;gap:6px;min-width:0">
            <span style="font-size:0.74rem;font-weight:700;color:var(--text-secondary)">${Math.round(val)}%</span>
            <div style="width:100%;max-width:48px;height:75%;display:flex;align-items:flex-end;background:var(--bg-muted);border-radius:10px;overflow:hidden">
              <div title="${escapeHtml(item[labelKey])}: ${val}%" style="width:100%;height:${pct}%;background:${escapeHtml(color)};border-radius:10px;transition:height 500ms ease"></div>
            </div>
            <span style="font-size:0.72rem;color:var(--text-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%">${escapeHtml(shortName)}</span>
          </div>`;
      }).join('')}
    </div>`;
}
