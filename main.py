import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional

from db.mongo import close_client
from db.conversations import (
    create_new_conversation,
    get_conversation,
    get_all_conversations,
    add_message,
    update_conversation_title,
)
from services.get_models_list import get_models_list
from services.chat_utilities import get_answer, stream_answer
from services.get_title import get_chat_title

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    close_client()


app = FastAPI(lifespan=lifespan)
templates = Jinja2Templates(directory="templates")


class ChatRequest(BaseModel):
    model: str
    message: str
    conv_id: Optional[str] = None


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.get("/api/models")
def api_models():
    try:
        return get_models_list()
    except Exception as e:
        logger.exception("api_models error")
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.get("/api/conversations")
def api_conversations():
    try:
        return get_all_conversations()
    except Exception as e:
        logger.exception("api_conversations error")
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.get("/api/conversations/{conv_id}")
def api_get_conversation(conv_id: str):
    try:
        doc = get_conversation(conv_id)
        if not doc:
            return JSONResponse(status_code=404, content={"error": "not found"})
        messages = [
            {"role": m["role"], "content": m["content"]}
            for m in doc.get("messages", [])
        ]
        return {"conv_id": conv_id, "title": doc["title"], "messages": messages}
    except Exception as e:
        logger.exception("api_get_conversation error")
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.post("/api/chat")
def api_chat(req: ChatRequest, background_tasks: BackgroundTasks):
    try:
        conv_id = req.conv_id
        is_new = not conv_id

        if conv_id:
            doc = get_conversation(conv_id)
            history = [
                {"role": m["role"], "content": m["content"]}
                for m in doc.get("messages", [])
            ]
        else:
            history = []

        history.append({"role": "user", "content": req.message})

        if is_new:
            conv_id = create_new_conversation(title=req.message[:60])

        add_message(conv_id, "user", req.message)

        full_answer = []

        def streamer():
            for chunk in stream_answer(req.model, history):
                if chunk == "data: [DONE]\n\n":
                    answer = "".join(full_answer)
                    add_message(conv_id, "assistant", answer)
                    if is_new:
                        background_tasks.add_task(generate_title_bg, conv_id, req.model, req.message)
                    yield chunk
                else:
                    import json
                    token = json.loads(chunk[6:])['token']
                    full_answer.append(token)
                    yield chunk

        return StreamingResponse(
            streamer(),
            media_type="text/event-stream",
            headers={"X-Conv-Id": conv_id}
        )
    except Exception as e:
        logger.exception("api_chat error")
        return JSONResponse(status_code=500, content={"error": str(e)})


def generate_title_bg(conv_id: str, model: str, user_query: str):
    try:
        title = get_chat_title(model, user_query)
        update_conversation_title(conv_id, title)
    except Exception:
        logger.exception("generate_title_bg failed for conv_id=%s", conv_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
