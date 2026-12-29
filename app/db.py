from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

mongo_client = None
mongo_db = None


async def init_db():
    global mongo_client, mongo_db
    mongo_client = AsyncIOMotorClient(settings.MONGO_URI)
    mongo_db = mongo_client[settings.MONGO_DB_NAME]


async def close_db():
    global mongo_client
    if mongo_client:
        mongo_client.close()


def get_mongo_db():
    return mongo_db