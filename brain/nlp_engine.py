"""
MoodMate — Rule-Based NLP Brain Engine
Zero external AI API. Pure Python keyword matching + response trees.

How it works:
  1. Tokenize & normalize user input
  2. Score each intent by pattern matches
  3. Select highest-scored intent (crisis always wins)
  4. Pick a randomized response from that intent's library
  5. Return response + suggested quick replies + mood to log
"""

import re
import random
from datetime import datetime

# ─────────────────────────────────────────────
#  MOOD DEFINITIONS
# ─────────────────────────────────────────────
MOODS = {
    "great": {"emoji": "😄", "label": "Great",  "score": 5, "color": "#4ade80"},
    "good":  {"emoji": "🙂", "label": "Good",   "score": 4, "color": "#a3e635"},
    "okay":  {"emoji": "😐", "label": "Okay",   "score": 3, "color": "#facc15"},
    "low":   {"emoji": "😔", "label": "Low",    "score": 2, "color": "#fb923c"},
    "rough": {"emoji": "😢", "label": "Rough",  "score": 1, "color": "#f87171"},
}

# ─────────────────────────────────────────────
#  INTENT PATTERNS  (keyword → intent)
# ─────────────────────────────────────────────
INTENT_PATTERNS = [
    ("crisis",    ["suicide", "kill myself", "end it all", "don't want to live",
                   "dont want to live", "self harm", "hurt myself", "end my life",
                   "want to die", "no reason to live"]),
    ("greeting",  ["hi", "hello", "hey", "good morning", "good evening",
                   "howdy", "sup", "what's up", "start"]),
    ("sad",       ["sad", "crying", "cry", "depressed", "depression", "unhappy",
                   "miserable", "heartbroken", "down", "blue", "hopeless",
                   "grief", "grieving", "broken"]),
    ("anxious",   ["anxious", "anxiety", "worried", "worry", "nervous", "stressed",
                   "stress", "panic", "panic attack", "overwhelmed", "scared",
                   "fear", "dread", "on edge", "tense", "uneasy"]),
    ("angry",     ["angry", "anger", "mad", "furious", "irritated", "frustrated",
                   "annoyed", "rage", "upset", "livid", "triggered"]),
    ("tired",     ["tired", "exhausted", "sleepy", "fatigue", "drained", "burnout",
                   "burnt out", "no energy", "low energy", "wiped out"]),
    ("happy",     ["happy", "excited", "joyful", "great day", "amazing", "fantastic",
                   "wonderful", "love today", "ecstatic", "thrilled", "good mood"]),
    ("lonely",    ["lonely", "alone", "isolated", "disconnected", "no friends",
                   "nobody", "no one cares", "feel invisible"]),
    ("confused",  ["confused", "lost", "unsure", "don't know", "dont know",
                   "uncertain", "stuck", "can't decide", "no direction"]),
    ("gratitude", ["thank", "thanks", "thank you", "appreciate", "helpful",
                   "helped me", "you're great", "love this"]),
    ("breathe",   ["breathing", "breathe", "breath", "calm down", "relax me",
                   "help me calm", "cant breathe", "can't breathe"]),
    ("help",      ["help", "tips", "advice", "suggestion", "what should i do",
                   "how to", "technique", "what can i do", "guide me"]),
    ("sleep",     ["can't sleep", "cant sleep", "insomnia", "sleep problem",
                   "nightmare", "awake all night", "sleep issues", "bad sleep"]),
    ("food",      ["not eating", "lost appetite", "eating too much", "binge",
                   "food", "hunger", "starving", "no appetite"]),
    ("work",      ["work", "job", "boss", "colleague", "office", "career",
                   "deadline", "fired", "resignation", "meeting", "project"]),
    ("relationship", ["relationship", "breakup", "broke up", "partner", "boyfriend",
                      "girlfriend", "spouse", "divorce", "cheated", "fighting with"]),
]

# ─────────────────────────────────────────────
#  RESPONSE LIBRARY
# ─────────────────────────────────────────────
RESPONSES = {
    "greeting": [
        "Hello! 🌿 I'm MoodMate, your daily wellness companion. How are you feeling today?",
        "Hey there 🌿 Glad you're here. Take a breath — you're in a safe space. How's your heart today?",
        "Hi! Welcome to MoodMate 🌿 I'm here to listen, support, and help you feel a little better. How are you doing?",
    ],
    "sad": [
        "I hear you, and I want you to know — it's completely okay to feel sad. Those feelings are valid. 💙\n\nWould it help to talk about what's weighing on you?",
        "Sadness can feel so heavy. You don't have to carry it alone right now. I'm here. 🌿\n\nWhat's been going on?",
        "I'm sorry you're going through this. Sometimes just naming what we feel helps it loosen its grip a little. What's making you feel this way?",
        "That sounds really painful. I want you to know — reaching out and talking about it is a brave thing. I'm listening. 💙",
    ],
    "anxious": [
        "Anxiety can feel so overwhelming — like your mind is running a marathon you didn't sign up for. 🌬️\n\nLet's slow things down together. Would you like to try a quick breathing exercise?",
        "I hear you. When anxiety hits, it can take over everything. You're not alone in this. 💙\n\nTry this: breathe in for 4 counts, hold for 4, out for 4. Just once. How does that feel?",
        "Stress and anxiety are signals — your body's way of saying it needs care. Let's give it some. 🌿\n\nWhat's the biggest thing on your mind right now?",
        "Overwhelm is real. When everything feels like too much, it helps to focus on just one breath at a time. 🌬️\n\nWhat's causing the most stress right now?",
    ],
    "angry": [
        "That frustration is valid! It's okay to feel angry — it's energy trying to tell you something. 🔥\n\nWhat happened? I'm listening.",
        "Anger can be exhausting to carry. Let's unpack it together. What triggered you today?",
        "It sounds like something really got to you. That's human. Want to vent? I've got time. 🌿",
    ],
    "tired": [
        "Exhaustion goes deeper than just sleep — sometimes it's our soul that's tired. 💙\n\nAre you burning the candle at both ends, or does it feel like more than that?",
        "Rest is not a reward, it's a necessity. Your body is asking for care. 🌙\n\nWhen did you last do something just for yourself?",
        "That drained feeling is real. Burnout sneaks up on us. Let's figure out where you can reclaim some energy. 🌿",
    ],
    "happy": [
        "That's wonderful to hear! 🎉 Positive moments deserve to be celebrated. What's bringing you joy right now?",
        "Love this energy! 🌟 Tell me all about what's making you feel so good!",
        "Yes! Soak it in! 🌿 What good thing happened today? Let's log this mood!",
    ],
    "lonely": [
        "Loneliness can ache in such a deep way. I want you to know — reaching out here was a brave thing. 💙\n\nTell me a little about your world right now.",
        "Even in a crowd, we can feel alone sometimes. That disconnect is real. 🌿\n\nI'm here with you. What's been missing?",
    ],
    "confused": [
        "It's okay not to have all the answers. Sometimes sitting with uncertainty is its own kind of strength. 🌿\n\nWhat's got you feeling stuck?",
        "Life gets murky sometimes. Let's slow down and look at it together. What's most confusing right now?",
    ],
    "gratitude": [
        "That really means a lot. 🌿 I'm glad I could help, even a little. How are you feeling now?",
        "You're so kind! 💙 Remember — reaching out and being kind to yourself is a real act of strength.",
    ],
    "breathe": [
        "Let's do a **4-7-8 breathing exercise** together:\n\n🌬️ Breathe IN for 4 seconds\n⏸ HOLD for 7 seconds\n💨 Breathe OUT for 8 seconds\n\nRepeat 3 times. Take your time. How do you feel after?",
        "Box breathing is great for this:\n\n🟦 IN — 4 counts\n🟦 HOLD — 4 counts\n🟦 OUT — 4 counts\n🟦 HOLD — 4 counts\n\nDo 4 rounds. You've got this 🌿",
    ],
    "help": [
        "I'm here to help! Here are some things I can support you with:\n\n🌿 Talk through your feelings\n😮‍💨 Guided breathing exercises\n📊 Track your daily mood\n✨ Wellness tips & techniques\n📖 Journaling prompts\n\nWhat would you like to explore?",
        "You can tell me anything here. Some ideas:\n• Tell me how you're feeling — I'll listen 💙\n• Ask for a breathing exercise\n• Get wellness tips for anxiety, sleep, focus & more\n• Check your mood tracker\n\nWhat do you need right now?",
    ],
    "crisis": [
        "I hear you, and I'm truly concerned about you. 💙\n\nPlease know you're not alone, and there are people who care deeply. Please reach out to a crisis line right now:\n\n🆘 **India:** iCall — 9152987821\n🆘 **US/Canada:** 988 Suicide & Crisis Lifeline\n🆘 **UK:** Samaritans — 116 123\n🆘 **International:** findahelpline.com\n\nWould you like to keep talking with me while you reach out?",
    ],
    "sleep": [
        "Sleep struggles are so draining. 🌙 Poor sleep affects everything — mood, focus, patience.\n\nA few things that really help:\n• Keep a consistent bedtime\n• No screens 30 minutes before bed\n• Try the 4-7-8 breathing exercise\n• Write your worries in your journal before sleep\n\nIs it trouble falling asleep, or staying asleep?",
    ],
    "food": [
        "Our relationship with food often reflects how we're feeling inside. 🌿\n\nAre you finding it hard to eat, or finding yourself eating for comfort? No judgment — I just want to understand.",
    ],
    "work": [
        "Work stress is one of the most common things people deal with — you're definitely not alone. 💼\n\nWhat's going on at work right now? Is it a deadline, a difficult person, or feeling undervalued?",
        "Job pressure can seep into every corner of life. Let's talk through it. 🌿\n\nWhat's the biggest work challenge you're facing right now?",
    ],
    "relationship": [
        "Relationship pain can cut really deep. I'm sorry you're going through this. 💙\n\nWould it help to talk about what happened?",
        "Connections with people matter so much to us — when they hurt, it hurts everywhere. I'm here. 🌿\n\nWhat's been going on?",
    ],
    "mood_followup": {
        "great": [
            "That's amazing! 🎉 What's been making things feel so good lately?",
            "So glad to hear it! 🌟 What's your secret today?",
        ],
        "good": [
            "Good is great! 🌿 What's been a highlight of your day?",
            "Glad things are going well. 🙂 Anything specific putting a smile on your face?",
        ],
        "okay": [
            "Okay days have their own quiet dignity. 🌿 Is there anything bringing you down, or just a neutral kind of day?",
            "Okay is totally valid. 💙 What would make today a little better?",
        ],
        "low": [
            "I'm sorry you're feeling low. 💙 That takes courage to acknowledge. What's weighing on you?",
            "Low days are hard. You don't have to face them alone. Want to talk about what's going on?",
        ],
        "rough": [
            "Rough days are real, and I'm glad you told me. 💙 What's been the hardest part?",
            "I'm here for you through the rough ones. 🌿 Do you want to talk, or would a calming exercise help more right now?",
        ],
    },
    "fallback": [
        "I'm here and I'm listening. 🌿 Can you tell me a little more about how you're feeling?",
        "Thank you for sharing that. I want to make sure I understand — can you say more?",
        "It sounds like there's a lot going on. I'm here for all of it. What feels most important right now?",
        "I hear you. 💙 How long have you been feeling this way?",
        "You reached out, and that matters. 🌿 I'm here — tell me what's on your mind.",
    ],
}

QUICK_REPLIES = {
    "greeting":      ["I feel great 😄", "I feel okay 😐", "I feel low 😔", "I'm stressed 😰"],
    "sad":           ["Talk it through 💬", "Breathing exercise 🌬️", "Give me a tip ✨", "Open journal 📖"],
    "anxious":       ["Try breathing exercise 🌬️", "Ground me 🌍", "Give me tips ✨", "I'll just vent"],
    "angry":         ["I'll vent 💬", "Help me calm down", "What can I do?"],
    "tired":         ["Energy tips ✨", "I can't sleep 🌙", "I'm burning out 🔥", "Talk it through"],
    "happy":         ["Log this mood! 😄", "Give me a wellness tip ✨", "I want to journal 📖"],
    "crisis":        ["I'll reach out for help", "Stay with me please", "I want to keep talking"],
    "breathe":       ["I feel better 💚", "I need more help", "Another technique", "Log my mood"],
    "help":          ["Breathing exercise 🌬️", "Wellness tips ✨", "Log my mood 📊", "Open journal 📖"],
    "sleep":         ["Give me the breathing exercise", "More tips", "I want to talk more"],
    "work":          ["Vent about it 💬", "Help me cope", "Breathing exercise 🌬️"],
    "relationship":  ["I want to talk 💬", "Help me process this", "Open journal 📖"],
    "fallback":      ["I feel anxious 😰", "I feel sad 😔", "I need help", "Give me a tip ✨"],
}

# ─────────────────────────────────────────────
#  NLP ENGINE
# ─────────────────────────────────────────────

def normalize(text: str) -> str:
    """Lowercase, strip punctuation, collapse whitespace."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s']", " ", text)
    return re.sub(r"\s+", " ", text)


def detect_intent(text: str) -> str:
    """Score every intent by pattern matches; return highest scorer."""
    norm = normalize(text)

    # Crisis is always highest priority
    crisis_patterns = next(p for name, p in INTENT_PATTERNS if name == "crisis")
    if any(kw in norm for kw in crisis_patterns):
        return "crisis"

    scores = {}
    for intent_name, patterns in INTENT_PATTERNS:
        score = sum(1 for kw in patterns if kw in norm)
        if score > 0:
            scores[intent_name] = score

    if not scores:
        return "fallback"
    return max(scores, key=scores.get)


def detect_mood_from_text(text: str):
    """Try to detect a mood word from text; returns mood key or None."""
    norm = normalize(text)
    if any(w in norm for w in ["great", "amazing", "fantastic", "wonderful", "excellent"]):
        return "great"
    if any(w in norm for w in ["good", "well", "nice", "decent"]):
        return "good"
    if any(w in norm for w in ["okay", "ok", "alright", "fine", "average"]):
        return "okay"
    if any(w in norm for w in ["low", "down", "sad", "not good", "not great", "could be better"]):
        return "low"
    if any(w in norm for w in ["rough", "terrible", "awful", "horrible", "worst", "very bad"]):
        return "rough"
    return None


def pick(arr: list, key: str = "") -> str:
    """Pick a random item from list."""
    if not arr:
        return "I'm here. Tell me more. 🌿"
    return random.choice(arr)


def build_mood_response(mood_key: str) -> dict:
    """Build the response for when a mood is explicitly selected."""
    mood    = MOODS[mood_key]
    replies = RESPONSES["mood_followup"][mood_key]
    text    = f"{mood['emoji']} Got it — you're feeling **{mood['label']}** today.\n\n{pick(replies)}"
    return {
        "text":          text,
        "intent":        "mood_selected",
        "quick_replies": ["Talk it through 💬", "Breathing exercise 🌬️", "Wellness tip ✨", "Open journal 📖"],
        "mood_to_log":   mood_key,
        "show_mood_picker": False,
    }


def get_response(user_text: str, session_stage: str = "chatting") -> dict:
    """
    Main entry point. Returns dict with:
      - text           : bot response string
      - intent         : detected intent
      - quick_replies  : list of suggestion chips
      - mood_to_log    : mood key if one was detected, else None
      - show_mood_picker: whether to show mood emoji buttons
    """
    if not user_text or not user_text.strip():
        return {
            "text": pick(RESPONSES["fallback"]),
            "intent": "fallback",
            "quick_replies": QUICK_REPLIES["fallback"],
            "mood_to_log": None,
            "show_mood_picker": False,
        }

    # Handle greeting / first message
    norm_text = normalize(user_text)
    intent = detect_intent(user_text)

    if intent == "greeting" or session_stage == "greeting":
        return {
            "text": pick(RESPONSES["greeting"]) + "\n\nHow would you describe your mood right now?",
            "intent": "greeting",
            "quick_replies": [],
            "mood_to_log": None,
            "show_mood_picker": True,
        }

    # Check if user typed a mood word when we expected one
    mood_key = detect_mood_from_text(user_text)
    if mood_key and session_stage in ("mood_asked",):
        return build_mood_response(mood_key)

    # Standard intent responses
    response_list = RESPONSES.get(intent)
    if isinstance(response_list, list) and response_list:
        return {
            "text":           pick(response_list),
            "intent":         intent,
            "quick_replies":  QUICK_REPLIES.get(intent, QUICK_REPLIES["fallback"]),
            "mood_to_log":    None,
            "show_mood_picker": False,
        }

    # Fallback
    return {
        "text":           pick(RESPONSES["fallback"]),
        "intent":         "fallback",
        "quick_replies":  QUICK_REPLIES["fallback"],
        "mood_to_log":    None,
        "show_mood_picker": False,
    }


def get_mood_response(mood_key: str) -> dict:
    """Called when user clicks a mood button directly."""
    if mood_key not in MOODS:
        return get_response("I'm not sure how I feel")
    return build_mood_response(mood_key)


# Export mood & tips data for use in routes
def get_all_moods():
    return MOODS

def get_all_wellness_tips():
    return WELLNESS_TIPS_DATA


WELLNESS_TIPS_DATA = [
    {
        "id": 1, "category": "breathing", "emoji": "🌬️",
        "title": "4-7-8 Breathing",
        "desc":  "Activates your parasympathetic nervous system and reduces anxiety instantly.",
        "steps": [
            "Find a comfortable seated position and close your eyes.",
            "Breathe in through your nose for exactly 4 counts.",
            "Hold your breath for 7 counts — don't let any air out.",
            "Exhale completely through your mouth for 8 counts.",
            "Repeat the cycle 3–4 times. Do this twice daily.",
        ]
    },
    {
        "id": 2, "category": "breathing", "emoji": "📦",
        "title": "Box Breathing",
        "desc":  "Used by Navy SEALs to stay calm under pressure. Works in any stressful moment.",
        "steps": [
            "Sit upright with your feet flat on the floor.",
            "Breathe in through your nose for 4 counts.",
            "Hold at the top for 4 counts.",
            "Exhale slowly for 4 counts.",
            "Hold at the bottom for 4 counts. Repeat 4 times.",
        ]
    },
    {
        "id": 3, "category": "grounding", "emoji": "🌍",
        "title": "5-4-3-2-1 Grounding",
        "desc":  "A sensory technique that pulls you out of anxiety and back into the present moment.",
        "steps": [
            "Name 5 things you can SEE around you right now.",
            "Name 4 things you can TOUCH — feel their texture.",
            "Name 3 things you can HEAR in this moment.",
            "Name 2 things you can SMELL (or like the smell of).",
            "Name 1 thing you can TASTE. Take a slow breath.",
        ]
    },
    {
        "id": 4, "category": "grounding", "emoji": "🧊",
        "title": "Cold Water Reset",
        "desc":  "Activates the dive reflex, rapidly slowing your heart rate and calming panic.",
        "steps": [
            "Fill a bowl or sink with cold water (add ice if possible).",
            "Take a deep breath and hold it.",
            "Submerge your face for 15–30 seconds.",
            "Come up slowly and breathe naturally.",
            "Repeat once or twice. Notice the calm that follows.",
        ]
    },
    {
        "id": 5, "category": "movement", "emoji": "🧘",
        "title": "3-Minute Body Scan",
        "desc":  "Release physical tension stored from stress and reconnect with your body.",
        "steps": [
            "Lie down or sit comfortably. Close your eyes.",
            "Start at the top of your head — notice any tension.",
            "Slowly move attention down: jaw, shoulders, chest, stomach, hips, legs, feet.",
            "At each area, consciously release and relax the muscles.",
            "End with 3 slow deep breaths. Open your eyes slowly.",
        ]
    },
    {
        "id": 6, "category": "movement", "emoji": "🚶",
        "title": "Mindful Walking",
        "desc":  "Turn an ordinary walk into a meditation that clears mental clutter.",
        "steps": [
            "Step outside or find a space to walk slowly.",
            "Focus entirely on the sensation of each footstep.",
            "Feel your heel, then toe, then the shift of weight.",
            "Notice sounds, smells, and what's around you.",
            "When your mind wanders, gently return to your steps.",
        ]
    },
    {
        "id": 7, "category": "mindset", "emoji": "🙏",
        "title": "Gratitude Reframe",
        "desc":  "3 minutes of gratitude practice rewires your brain toward positivity.",
        "steps": [
            "Grab a notebook or open the journal section.",
            "Write 3 things you're grateful for today — be specific.",
            "For each one, write WHY you're grateful for it.",
            "Close your eyes and really feel the gratitude for 10 seconds.",
            "Do this every morning or evening for 21 days.",
        ]
    },
    {
        "id": 8, "category": "mindset", "emoji": "🪞",
        "title": "Cognitive Reframe",
        "desc":  "Challenge anxious thoughts by examining the evidence for and against them.",
        "steps": [
            "Write down the anxious or negative thought exactly as it appears.",
            "Ask: 'What's the evidence this is true?'",
            "Ask: 'What's the evidence this is NOT true?'",
            "Ask: 'What would I tell a friend who had this thought?'",
            "Write a more balanced, realistic version of the thought.",
        ]
    },
    {
        "id": 9, "category": "mindset", "emoji": "⏸️",
        "title": "The STOP Technique",
        "desc":  "A mindfulness micro-practice you can use anywhere, anytime stress hits.",
        "steps": [
            "S — STOP whatever you're doing. Just pause.",
            "T — TAKE a deep breath (or three).",
            "O — OBSERVE: your thoughts, feelings, body sensations.",
            "P — PROCEED with awareness and intention.",
            "Repeat whenever overwhelmed. Takes under 30 seconds.",
        ]
    },
    {
        "id": 10, "category": "movement", "emoji": "💪",
        "title": "2-Minute Shake",
        "desc":  "Animals shake off stress naturally. Humans can too — it releases stored tension.",
        "steps": [
            "Stand with your feet shoulder-width apart.",
            "Start gently bouncing your knees, letting your body shake.",
            "Let the shake travel up through hips, belly, chest, shoulders.",
            "Let your arms hang loose and shake freely.",
            "Do this for 2 minutes. Breathe naturally throughout.",
        ]
    },
    {
        "id": 11, "category": "grounding", "emoji": "🏝️",
        "title": "Safe Place Visualization",
        "desc":  "Create a mental sanctuary you can return to whenever you need calm.",
        "steps": [
            "Close your eyes and take 3 slow breaths.",
            "Imagine a place where you feel completely safe and peaceful.",
            "It can be real or imagined — a beach, a cozy room, a forest.",
            "Fill in the details: colors, sounds, smells, how the air feels.",
            "Spend 3–5 minutes here. This place is always available to you.",
        ]
    },
    {
        "id": 12, "category": "breathing", "emoji": "🌊",
        "title": "Ocean Breathing",
        "desc":  "A yoga technique (Ujjayi breath) that calms the mind and creates internal heat.",
        "steps": [
            "Breathe in through your nose with your mouth closed.",
            "Exhale through your nose, slightly constricting the back of your throat.",
            "The exhale should sound like a gentle ocean wave.",
            "Keep the breath slow and even — about 4-5 counts each way.",
            "Do this for 2–3 minutes to feel deeply relaxed.",
        ]
    },
]
