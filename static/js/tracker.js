/**
 * MoodMate — Mood Tracker UI Module
 * Fetches data from /api/mood/* and renders the 35-day heatmap + stats.
 */

const Tracker = (() => {

  const MOODS = {
    great: { emoji: "😄", label: "Great",  color: "#4ade80" },
    good:  { emoji: "🙂", label: "Good",   color: "#a3e635" },
    okay:  { emoji: "😐", label: "Okay",   color: "#facc15" },
    low:   { emoji: "😔", label: "Low",    color: "#fb923c" },
    rough: { emoji: "😢", label: "Rough",  color: "#f87171" },
  };

  async function render() {
    const grid    = document.getElementById("trackerGrid");
    const statsEl = document.getElementById("moodStats");
    if (!grid) return;

    let logs  = [];
    let stats = { total: 0, average_score: 0, top_mood: null, streak: 0 };

    try {
      [logs, stats] = await Promise.all([API.getMoodHistory(), API.getMoodStats()]);
    } catch { /* silently fail — show empty grid */ }

    // Build date → mood_key map
    const moodMap = {};
    logs.forEach(l => { moodMap[l.date] = l.mood_key; });

    const today = new Date();
    const cells = [];
    for (let i = 34; i >= 0; i--) {
      const d   = new Date(today);
      d.setDate(d.getDate() - i);
      const key = d.toISOString().slice(0, 10);
      cells.push({ key, day: d.getDate(), moodKey: moodMap[key] || null });
    }

    const todayKey = today.toISOString().slice(0, 10);

    grid.innerHTML = cells.map(({ key, day, moodKey }) => {
      const mood    = moodKey ? MOODS[moodKey] : null;
      const isToday = key === todayKey;
      return `
        <div class="tracker-cell ${moodKey ? "has-mood" : ""}"
          style="${mood ? `background:${mood.color}22;border-color:${mood.color}66;` : ""}"
          title="${key}${mood ? " — " + mood.label : ""}">
          ${mood
            ? `<span style="font-size:16px">${mood.emoji}</span>`
            : `<span class="cell-day" style="color:${isToday ? "#22c55e" : ""}">${day}</span>`}
        </div>`;
    }).join("");

    // Stats
    if (!stats.total) {
      statsEl.innerHTML = `<div class="stat-card"><span class="stat-value" style="font-size:20px">🌿</span><span class="stat-label">Chat to start logging moods!</span></div>`;
      return;
    }

    statsEl.innerHTML = `
      <div class="stat-card">
        <span class="stat-value">${stats.total}</span>
        <span class="stat-label">Days logged</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">${stats.average_score}/5</span>
        <span class="stat-label">Avg mood score</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">${stats.top_mood_emoji || "?"}</span>
        <span class="stat-label">Most common: ${stats.top_mood_label || stats.top_mood}</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">🔥${stats.streak}</span>
        <span class="stat-label">Day streak</span>
      </div>`;
  }

  async function updateStreakBadge() {
    try {
      const { streak } = await API.getStreak();
      const el = document.getElementById("streakCount");
      if (el) el.textContent = streak;
    } catch {}
  }

  return { render, updateStreakBadge };
})();
