from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from .services import gemini_chat

MAX_QUESTIONS_PER_SESSION = 10  # <- change ici si tu veux


@require_http_methods(["GET", "POST"])
def chatbot_view(request):
    # Historique stocké en session
    chat_history = request.session.get("chat_history", [])
    question_count = request.session.get("question_count", 0)

    if request.method == "POST":
        user_message = request.POST.get("message", "").strip()

        # Limite
        if question_count >= MAX_QUESTIONS_PER_SESSION:
            bot_reply = (
                f"⛔ Limite atteinte : {MAX_QUESTIONS_PER_SESSION} questions par session.\n"
                "Rafraîchis la page / ouvre une nouvelle session si besoin."
            )
            chat_history.append({"role": "bot", "text": bot_reply})
        else:
            # Ajoute message user
            if user_message:
                chat_history.append({"role": "user", "text": user_message})

                # Appel Gemini (ton service gère sport-only + 429)
                bot_reply = gemini_chat(user_message)
                chat_history.append({"role": "bot", "text": bot_reply})

                question_count += 1
                request.session["question_count"] = question_count

        request.session["chat_history"] = chat_history
        request.session.modified = True

    return render(request, "chatbot/chatbot.html", {
        "chat_history": chat_history,
        "question_count": question_count,
        "max_questions": MAX_QUESTIONS_PER_SESSION,
    })