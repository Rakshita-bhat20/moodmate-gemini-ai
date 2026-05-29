/**
 * MoodMate — Journal UI Module
 * Talks to /api/journal/* to save, load, and delete entries.
 */

const Journal = (() => {

  function escapeHtml(str) {
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  async function render() {
    const container = document.getElementById("journalEntries");
    if (!container) return;

    let entries = [];
    try { entries = await API.getJournalEntries(); }
    catch {
      container.innerHTML = `<p style="color:var(--muted);padding:24px">Could not load entries.</p>`;
      return;
    }

    if (!entries.length) {
      container.innerHTML = `
        <div style="text-align:center;padding:40px;color:var(--muted)">
          <div style="font-size:36px;margin-bottom:12px">📖</div>
          <div>Your journal is empty. Write your first entry above.</div>
          <div style="font-size:13px;margin-top:8px;opacity:.6">Everything stays on your device.</div>
        </div>`;
      return;
    }

    container.innerHTML = entries.map(e => `
      <div class="journal-entry-card">
        <div class="journal-entry-meta">
          <span class="journal-entry-date">📅 ${e.created_at}</span>
          <button class="journal-entry-delete" data-id="${e.id}" aria-label="Delete" title="Delete">🗑</button>
        </div>
        <div class="journal-entry-text">${escapeHtml(e.content)}</div>
      </div>`).join("");

    container.querySelectorAll(".journal-entry-delete").forEach(btn => {
      btn.addEventListener("click", async () => {
        if (!confirm("Delete this entry?")) return;
        try {
          await API.deleteJournalEntry(parseInt(btn.dataset.id));
          render();
        } catch { alert("Could not delete entry."); }
      });
    });
  }

  function init() {
    const dateEl = document.getElementById("journalDate");
    if (dateEl) {
      dateEl.textContent = new Date().toLocaleDateString("en-IN", {
        weekday: "long", year: "numeric", month: "long", day: "numeric"
      });
    }

    const saveBtn = document.getElementById("saveJournal");
    const input   = document.getElementById("journalInput");

    if (saveBtn && input) {
      saveBtn.addEventListener("click", async () => {
        const text = input.value.trim();
        if (!text) return;
        try {
          await API.saveJournalEntry(text);
          input.value = "";
          saveBtn.textContent = "✓ Saved!";
          saveBtn.style.background = "linear-gradient(135deg,#0d9488,#2dd4bf)";
          setTimeout(() => {
            saveBtn.textContent = "Save Entry";
            saveBtn.style.background = "";
          }, 1800);
          render();
        } catch { alert("Could not save entry."); }
      });
    }

    render();
  }

  return { init, render };
})();
