/**
 * MoodMate — Main App Controller
 * Wires together Chat, Tracker, Tips, Journal, navigation, and clear functions.
 */

(function () {

  const userInput = document.getElementById("userInput");
  const sendBtn   = document.getElementById("sendBtn");

  // ── Send a user message ──
  async function handleSend(text) {
    const msg = (text || userInput.value).trim();
    if (!msg) return;
    userInput.value = "";
    autoResize();

    Chat.clearQuickReplies();
    Chat.addMessage(msg, "user");
    Chat.showTyping();

    try {
      const result = await API.sendMessage(msg);
      Chat.hideTyping();
      Chat.addMessage(result.text, "bot");

      if (result.show_mood_picker) {
        Chat.appendMoodPicker(handleMoodSelected);
      }

      if (result.mood_to_log) {
        await API.logMood(result.mood_to_log);
        Tracker.updateStreakBadge();
      }

      Chat.setQuickReplies(result.quick_replies || [], handleSend);

      // Handle navigation chips
      checkNavigationChips(msg);

    } catch {
      Chat.hideTyping();
      Chat.addMessage("Sorry, I had a hiccup. Are you still there? 🌿", "bot");
    }
  }

  // ── Mood button selected ──
  async function handleMoodSelected(moodKey) {
    const MOOD_LABELS = { great:"😄 Great", good:"🙂 Good", okay:"😐 Okay", low:"😔 Low", rough:"😢 Rough" };
    Chat.addMessage(MOOD_LABELS[moodKey] || moodKey, "user");
    Chat.showTyping();

    try {
      const result = await API.selectMood(moodKey);
      Chat.hideTyping();
      Chat.addMessage(result.text, "bot");

      if (result.mood_to_log) {
        await API.logMood(result.mood_to_log);
        Tracker.updateStreakBadge();
      }

      Chat.setQuickReplies(result.quick_replies || [], handleSend);
    } catch {
      Chat.hideTyping();
      Chat.addMessage("Got it! How are you feeling? 🌿", "bot");
    }
  }

  // ── Navigation from chat text ──
  function checkNavigationChips(text) {
    const t = text.toLowerCase();
    if (t.includes("tracker") || t.includes("log my mood")) switchView("tracker");
    else if (t.includes("wellness tip") || t.includes("tips") || t.includes("technique")) switchView("tips");
    else if (t.includes("journal")) switchView("journal");
  }

  // ── View switching ──
  function switchView(name) {
    document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
    document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active"));
    const view = document.getElementById("view-" + name);
    const btn  = document.querySelector(`[data-view="${name}"]`);
    if (view) view.classList.add("active");
    if (btn)  btn.classList.add("active");
    if (name === "tracker") Tracker.render();
    if (name === "tips")    Tips.render();
    if (name === "journal") Journal.render();
  }
  window.switchView = switchView;

  // ── Auto-resize textarea ──
  function autoResize() {
    userInput.style.height = "auto";
    userInput.style.height = Math.min(userInput.scrollHeight, 120) + "px";
  }

  // ── Input listeners ──
  sendBtn.addEventListener("click",   () => handleSend());
  userInput.addEventListener("keydown", e => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); }
  });
  userInput.addEventListener("input", autoResize);

  // ── Sidebar toggle ──
  document.getElementById("sidebarToggle").addEventListener("click", () => {
    document.getElementById("sidebar").classList.toggle("collapsed");
  });

  // ── Nav buttons ──
  document.querySelectorAll(".nav-btn").forEach(btn => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });

  // ── Clear all ──
  document.getElementById("clearHistory").addEventListener("click", async () => {
    if (!confirm("Clear all data (chat, moods, journal)? This cannot be undone.")) return;
    try {
      await Promise.all([API.clearChat(), API.clearMoods(), API.clearJournal()]);
      document.getElementById("chatWindow").innerHTML = "";
      Chat.clearQuickReplies();
      document.getElementById("streakCount").textContent = "0";
      Tracker.render();
      Journal.render();
      // Trigger a fresh greeting
      setTimeout(() => startGreeting(), 400);
    } catch { alert("Could not clear data."); }
  });

  // ── Start greeting sequence ──
  async function startGreeting() {
    Chat.showTyping();
    try {
      const result = await API.sendMessage("hello");
      Chat.hideTyping();
      Chat.addMessage(result.text, "bot");
      if (result.show_mood_picker) Chat.appendMoodPicker(handleMoodSelected);
      Chat.setQuickReplies(result.quick_replies || [], handleSend);
    } catch {
      Chat.hideTyping();
      Chat.addMessage("Hello! 🌿 I'm MoodMate. How are you feeling today?", "bot");
    }
  }

  // ── Boot ──
  async function init() {
    Tips.initFilters();
    Tips.render();
    Journal.init();
    Tracker.render();
    Tracker.updateStreakBadge();

    const hadHistory = await Chat.loadHistory();
    if (!hadHistory) {
      setTimeout(startGreeting, 500);
    } else {
      Chat.setQuickReplies(["I'm back 👋", "Log my mood 📊", "Breathing exercise 🌬️", "Wellness tips ✨"], handleSend);
    }
  }

  init();

})();
