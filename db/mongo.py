import logging
from pymongo import MongoClient
from config.settings import Settings

logger = logging.getLogger(__name__)
settings = Settings()

_client: MongoClient = MongoClient(settings.MONGO_DB_URL)
_db = _client[settings.MONGO_DB_NAME]

def get_collections(name: str):
    return _db[name]

def close_client():
    try:
        _client.close()
    except Exception:
        logger.exception("Error closing MongoClient")
