/**
 * MoodMate — Wellness Tips UI Module
 * Fetches tips from /api/tips/ and renders cards + modal.
 */

const Tips = (() => {

  const modal      = document.getElementById("tipModal");
  const modalClose = document.getElementById("tipModalClose");

  async function render(category = "all") {
    const grid = document.getElementById("tipsGrid");
    if (!grid) return;

    let tips = [];
    try { tips = await API.getTips(category === "all" ? "" : category); }
    catch { grid.innerHTML = `<p style="color:var(--muted);padding:24px">Could not load tips.</p>`; return; }

    grid.innerHTML = tips.map(tip => `
      <div class="tip-card ${tip.category}" data-id="${tip.id}" tabindex="0" role="button" aria-label="${tip.title}">
        <span class="tip-emoji">${tip.emoji}</span>
        <div class="tip-title">${tip.title}</div>
        <div class="tip-desc">${tip.desc}</div>
        <span class="tip-tag">${tip.category}</span>
      </div>`).join("");

    grid.querySelectorAll(".tip-card").forEach(card => {
      card.addEventListener("click",   () => openModal(parseInt(card.dataset.id)));
      card.addEventListener("keydown", e => { if (e.key === "Enter") openModal(parseInt(card.dataset.id)); });
    });
  }

  async function openModal(id) {
    let tip;
    try { tip = await API.getTip(id); }
    catch { return; }

    document.getElementById("tipModalEmoji").textContent = tip.emoji;
    document.getElementById("tipModalTitle").textContent = tip.title;
    document.getElementById("tipModalDesc").textContent  = tip.desc;
    document.getElementById("tipModalSteps").innerHTML   = tip.steps.map((s, i) => `
      <li>
        <span class="step-num">${i + 1}</span>
        <span>${s}</span>
      </li>`).join("");

    modal.hidden = false;
  }

  function closeModal() { modal.hidden = true; }

  function initFilters() {
    document.querySelectorAll(".filter-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".filter-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        render(btn.dataset.category);
      });
    });

    modalClose.addEventListener("click", closeModal);
    modal.addEventListener("click", e => { if (e.target === modal) closeModal(); });
    document.addEventListener("keydown", e => { if (e.key === "Escape") closeModal(); });
  }

  return { render, initFilters };
})();
