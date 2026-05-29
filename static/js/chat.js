/**
 * MoodMate — Chat UI Module
 * Handles all chat rendering, message display, mood picker, typing indicator.
 */

const Chat = (() => {

  const MOODS = {
    great: { emoji: "😄", label: "Great"  },
    good:  { emoji: "🙂", label: "Good"   },
    okay:  { emoji: "😐", label: "Okay"   },
    low:   { emoji: "😔", label: "Low"    },
    rough: { emoji: "😢", label: "Rough"  },
  };

  const chatWindow  = document.getElementById("chatWindow");
  const botAvatar   = document.getElementById("botAvatar");
  const qrContainer = document.getElementById("quickReplies");

  function timestamp() {
    return new Date().toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });
  }

  function formatText(text) {
    return text
      .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
      .replace(/\n/g, "<br>");
  }

  function scrollBottom() {
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  // ── Render a single message ──
  function addMessage(text, role) {
    const div = document.createElement("div");
    div.className = `msg ${role}`;

    if (role === "bot") {
      div.innerHTML = `
        <div class="msg-avatar">🌿</div>
        <div>
          <div class="msg-bubble">${formatText(text)}</div>
          <div class="msg-time">${timestamp()}</div>
        </div>`;
    } else {
      div.innerHTML = `
        <div class="msg-avatar" style="background:rgba(34,197,94,0.08);border-color:rgba(34,197,94,0.2)">👤</div>
        <div>
          <div class="msg-bubble">${formatText(text)}</div>
          <div class="msg-time" style="text-align:right">${timestamp()}</div>
        </div>`;
    }

    chatWindow.appendChild(div);
    scrollBottom();
    return div;
  }

  // ── Mood emoji picker ──
  function appendMoodPicker(onSelect) {
    const wrapper = document.createElement("div");
    wrapper.className = "msg bot";
    wrapper.innerHTML = `
      <div class="msg-avatar">🌿</div>
      <div>
        <div class="msg-bubble">
          <div class="mood-pick-grid">
            ${Object.entries(MOODS).map(([key, m]) => `
              <button class="mood-pick-btn" data-mood="${key}" aria-label="${m.label}">
                ${m.emoji}
                <span class="mood-label">${m.label}</span>
              </button>`).join("")}
          </div>
        </div>
      </div>`;

    wrapper.querySelectorAll(".mood-pick-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.mood;
        wrapper.remove();
        onSelect(key);
      });
    });

    chatWindow.appendChild(wrapper);
    scrollBottom();
  }

  // ── Typing indicator ──
  function showTyping() {
    const el = document.createElement("div");
    el.id = "typingIndicator";
    el.className = "msg bot";
    el.innerHTML = `
      <div class="msg-avatar">🌿</div>
      <div class="typing-indicator">
        <span></span><span></span><span></span>
      </div>`;
    chatWindow.appendChild(el);
    scrollBottom();
    botAvatar.classList.add("thinking");
  }

  function hideTyping() {
    const el = document.getElementById("typingIndicator");
    if (el) el.remove();
    botAvatar.classList.remove("thinking");
  }

  // ── Quick reply chips ──
  function setQuickReplies(chips, onClick) {
    qrContainer.innerHTML = "";
    if (!chips || !chips.length) return;
    chips.forEach(label => {
      const btn = document.createElement("button");
      btn.className = "chip";
      btn.textContent = label;
      btn.addEventListener("click", () => {
        qrContainer.innerHTML = "";
        onClick(label);
      });
      qrContainer.appendChild(btn);
    });
  }

  function clearQuickReplies() {
    qrContainer.innerHTML = "";
  }

  // ── Load history from backend ──
  async function loadHistory() {
    try {
      const msgs = await API.getChatHistory();
      if (!msgs.length) return false;
      msgs.forEach(m => addMessage(m.content, m.role));
      return true;
    } catch { return false; }
  }

  return { addMessage, appendMoodPicker, showTyping, hideTyping, setQuickReplies, clearQuickReplies, loadHistory };
})();
