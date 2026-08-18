import ollama
from fastapi.responses import StreamingResponse
import json

def get_answer(model_name: str, chat_history: list) -> str:
    messages = [{"role": "system", "content": "You are a helpful chat assistant."}]
    for msg in chat_history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    response = ollama.chat(model=model_name, messages=messages)
    return response["message"]["content"]

def stream_answer(model_name: str, chat_history: list):
    messages = [{"role": "system", "content": "You are a helpful chat assistant."}]
    for msg in chat_history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    for chunk in ollama.chat(model=model_name, messages=messages, stream=True):
        token = chunk["message"]["content"]
        yield f"data: {json.dumps({'token': token})}\n\n"
    yield "data: [DONE]\n\n"
