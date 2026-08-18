import logging
import requests
from requests.exceptions import RequestException
from config.settings import Settings

logger = logging.getLogger(__name__)
settings = Settings()

def get_models_list() -> list[str]:
    try:
        res = requests.get(f"{settings.OLLAMA_URL}/api/tags", timeout=5)
        if res.status_code == 200:
            return [m["name"] for m in res.json().get("models", [])]
    except RequestException as e:
        logger.warning("Could not reach Ollama API, falling back to env: %s", e)
    return [m.strip() for m in settings.OLLAMA_MODELS.split(",") if m.strip()]
