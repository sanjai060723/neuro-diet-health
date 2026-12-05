export function renderScreenDonut(container, screenUsage, labels) {
  const cleanLabel = (raw) => String(raw || "").replace(/\s*\*+/g, "").replace(/\s*\([^)]*\)/g, "").trim();
  const items = [
    { key: "phone", label: cleanLabel(labels.phoneLabel), value: Number(screenUsage.phone_hours || 0), color: "#38bdf8" },
    { key: "laptop", label: cleanLabel(labels.laptopLabel), value: Number(screenUsage.laptop_hours || 0), color: "#818cf8" },
    { key: "tv", label: cleanLabel(labels.tvLabel), value: Number(screenUsage.tv_hours || 0), color: "#f59e0b" },
    { key: "tablet", label: cleanLabel(labels.tabletLabel), value: Number(screenUsage.tablet_hours || 0), color: "#34d399" }
  ];

  const total = items.reduce((acc, it) => acc + it.value, 0);
  if (total <= 0) {
    container.innerHTML = `<p class="muted-text">0 hrs/day</p>`;
    return;
  }

  const radius = 58;
  const circumference = 2 * Math.PI * radius;
  let offset = 0;

  const segments = items
    .filter((it) => it.value > 0)
    .map((it) => {
      const dash = (it.value / total) * circumference;
      const seg = `<circle cx="80" cy="80" r="${radius}" fill="transparent" stroke="${it.color}" stroke-width="22" stroke-dasharray="${dash} ${circumference - dash}" stroke-dashoffset="${-offset}" />`;
      offset += dash;
      return seg;
    })
    .join("");

  const legend = items
    .map(
      (it) => `
      <div class="legend-item">
        <span class="legend-dot" style="background:${it.color}"></span>
        <span class="legend-name">${it.label}</span>
        <strong>${it.value.toFixed(1)}h</strong>
      </div>`
    )
    .join("");

  container.innerHTML = `
    <div class="donut-layout">
      <svg viewBox="0 0 160 160" class="donut-svg" aria-label="Screen Usage Chart">
        <circle cx="80" cy="80" r="${radius}" fill="transparent" stroke="rgba(148,163,184,0.18)" stroke-width="22" />
        <g transform="rotate(-90 80 80)">${segments}</g>
        <text x="80" y="76" text-anchor="middle" class="donut-total">${total.toFixed(1)}h</text>
        <text x="80" y="96" text-anchor="middle" class="donut-sub">/ day</text>
      </svg>
      <div class="donut-legend">${legend}</div>
    </div>
  `;
}

export function renderHabitComparisonBars(container, habitItems) {
  if (!Array.isArray(habitItems) || habitItems.length === 0) {
    container.innerHTML = "";
    return;
  }

  const rows = habitItems
    .map((item) => {
      const curr = Math.max(0, Math.min(100, Number(item.score_current || 0)));
      const target = Math.max(0, Math.min(100, Number(item.score_target || 100)));
      return `
        <div class="audit-bar-row">
          <div class="audit-bar-head">
            <strong>${escapeHtml(item.habit_area)}</strong>
            <span class="muted-text">${escapeHtml(item.current_status)} → ${escapeHtml(item.target_status)}</span>
          </div>
          <div class="bar-track" title="Current: ${curr}% | Target: ${target}%">
            <div class="bar-target" style="width:${target}%"></div>
            <div class="bar-current" style="width:${curr}%"></div>
          </div>
          <div class="audit-bar-scores">
            <span>Now: ${curr}/100</span>
            <span>Goal: ${target}/100</span>
          </div>
        </div>
      `;
    })
    .join("");

  container.innerHTML = `<div class="audit-bars-wrap">${rows}</div>`;
}

function escapeHtml(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
