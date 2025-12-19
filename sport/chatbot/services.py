import re
from django.conf import settings
from google import genai

SPORT_KEYWORDS = [
    "sport", "fitness", "musculation", "gym", "salle", "entrainement", "entraînement",
    "cardio", "course", "running", "football", "basket", "tennis", "natation",
    "yoga", "pilates", "crossfit", "étirement", "echauffement", "échauffement",
    "récupération", "blessure", "performance", "endurance", "force"
]

def normalize(text: str) -> str:
    t = (text or "").lower()
    t = re.sub(r"\s+", " ", t).strip()
    return t

def is_allowed_sport_topic(text: str) -> bool:
    t = normalize(text)
    # autorisé si au moins un mot-clé est présent
    return any(k in t for k in SPORT_KEYWORDS)

def gemini_chat(prompt: str, model: str = "gemini-2.5-flash") -> str:
    prompt = (prompt or "").strip()
    if not prompt:
        return "Pose une question sur : sport, fitness, musculation, cardio, etc."

    # ✅ Filtre STRICT avant appel API
    if not is_allowed_sport_topic(prompt):
        return (
            "Je réponds uniquement aux sujets suivants : "
            "sport, fitness, musculation, gym, salle, entraînement, cardio, course, running, "
            "football, basket, tennis, natation, yoga, pilates, crossfit, étirement, "
            "échauffement, récupération, blessure, performance, endurance, force."
        )

    api_key = getattr(settings, "GEMINI_API_KEY", None)
    if not api_key:
        raise ValueError("GEMINI_API_KEY manquante. Vérifie settings.py et .env")

    client = genai.Client(api_key=api_key)

    try:
        resp = client.models.generate_content(
            model=model,
            contents=(
                "Tu es un coach sportif. Réponds uniquement sur ces thèmes : "
                + ", ".join(SPORT_KEYWORDS) +
                ". Si ce n'est pas dans ces thèmes, refuse.\n\n"
                f"Question: {prompt}"
            ),
        )
        return (resp.text or "").strip() or "Je n’ai pas pu générer une réponse."
    except Exception as e:
        msg = str(e)
        if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
            return "⏳ Quota Gemini atteint. Attends ~1 minute puis réessaie."
        return f"⚠️ Erreur Gemini: {msg}"