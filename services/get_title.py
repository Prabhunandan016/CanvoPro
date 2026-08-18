import ollama

def get_chat_title(model: str, user_query: str) -> str:
    prompt = (
        f"Generate a short title (max 6 words) for this query: {user_query}\n"
        "Reply with only the title, no explanation."
    )
    response = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
    return response["message"]["content"].strip()
