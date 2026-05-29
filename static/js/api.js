/**
 * MoodMate — API Client
 * All HTTP calls to the Flask backend go through here.
 * Base URL is the same origin (no CORS needed).
 */

const API = (() => {

  async function request(method, path, body = null) {
    const opts = {
      method,
      headers: { "Content-Type": "application/json" },
    };
    if (body) opts.body = JSON.stringify(body);
    try {
      const res  = await fetch(path, opts);
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Request failed");
      return data;
    } catch (err) {
      console.error(`API ${method} ${path}:`, err);
      throw err;
    }
  }

  return {
    // ── Chat ──
    sendMessage:  (message)  => request("POST", "/api/chat/send",    { message }),
    selectMood:   (mood_key) => request("POST", "/api/chat/mood",    { mood_key }),
    getChatHistory:()        => request("GET",  "/api/chat/history"),
    clearChat:    ()         => request("DELETE","/api/chat/history"),

    // ── Mood ──
    logMood:      (mood_key) => request("POST", "/api/mood/log",     { mood_key }),
    getMoodHistory:()        => request("GET",  "/api/mood/history"),
    getMoodStats: ()         => request("GET",  "/api/mood/stats"),
    getStreak:    ()         => request("GET",  "/api/mood/streak"),
    clearMoods:   ()         => request("DELETE","/api/mood/all"),

    // ── Journal ──
    saveJournalEntry: (content, mood_key) =>
                                request("POST", "/api/journal/entries", { content, mood_key }),
    getJournalEntries:()     => request("GET",  "/api/journal/entries"),
    deleteJournalEntry:(id)  => request("DELETE",`/api/journal/entries/${id}`),
    clearJournal:     ()     => request("DELETE","/api/journal/all"),

    // ── Tips ──
    getTips:      (category) => request("GET",  `/api/tips/${category ? "?category=" + category : ""}`),
    getTip:       (id)       => request("GET",  `/api/tips/${id}`),
  };
})();
