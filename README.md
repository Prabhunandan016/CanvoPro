# ConvoPro — Local ChatGPT Clone

A fully local, private AI chat application built with FastAPI, Ollama, and MongoDB. No data leaves your machine.

## Tech Stack

- **Frontend** — HTML, CSS, JavaScript (vanilla)
- **Backend** — FastAPI + Uvicorn
- **LLM** — Ollama (runs models locally)
- **Database** — MongoDB (stores chat history)

## Features

- Chat with any locally installed Ollama model
- Switch models from the UI dropdown
- Persistent chat history stored in MongoDB
- Streaming responses (tokens appear word by word)
- Auto-generated conversation titles
- Fully local and private — no API keys needed

## Project Structure

```
ConvoPro/
├── config/
│   └── settings.py          # Pydantic settings from .env
├── db/
│   ├── mongo.py             # MongoDB client
│   └── conversations.py     # CRUD operations for conversations
├── llm_factory/
│   └── get_llm.py           # LLM instance factory
├── services/
│   ├── chat_utilities.py    # get_answer + stream_answer via Ollama
│   ├── get_models_list.py   # Fetch available Ollama models
│   └── get_title.py         # Auto-generate conversation title
├── templates/
│   └── index.html           # Frontend (HTML/CSS/JS)
├── main.py                  # FastAPI app + all endpoints
├── requirements.txt
└── .env
```

## Prerequisites

- [Python 3.10+](https://www.python.org/)
- [Ollama](https://ollama.com/) installed and running
- [MongoDB](https://www.mongodb.com/) running locally

## Setup

1. Clone the repo
   ```bash
   git clone <repo-url>
   cd ConvoPro
   ```

2. Create and activate virtual environment
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS/Linux
   ```

3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env` template and fill in your values
   ```bash
   cp .env.example .env
   ```

   ```env
   MONGO_DB_URL=mongodb://localhost:27017/
   MONGO_DB_NAME=chat_history
   OLLAMA_URL=http://localhost:11434
   OLLAMA_MODELS=gemma2:2b,llama3.2:latest
   ```

5. Pull at least one Ollama model
   ```bash
   ollama pull gemma2:2b
   ```

6. Start the app
   ```bash
   uvicorn main:app --reload
   ```

7. Open [http://localhost:8000](http://localhost:8000)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Serves the chat UI |
| GET | `/api/models` | List available Ollama models |
| GET | `/api/conversations` | Get all past conversations |
| GET | `/api/conversations/{id}` | Get a specific conversation |
| POST | `/api/chat` | Send a message (streaming SSE) |

## Performance Tips

- Use smaller models (`gemma2:2b`, `llama3.2`) for faster responses on CPU
- If you have an NVIDIA GPU, Ollama will automatically use it for much faster inference
- Avoid `gemma4:26b` on CPU-only machines — it will be very slow

## Deployment

Planned: Docker + AWS EC2
