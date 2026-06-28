import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

client: AsyncIOMotorClient = None
db = None

async def connect_db():
    global client, db
    uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    db_name = os.getenv("DATABASE_NAME", "resume_screener")
    client = AsyncIOMotorClient(uri)
    db = client[db_name]
    # Create indexes
    await db.resumes.create_index("candidate_id")
    await db.jobs.create_index("created_at")
    await db.rankings.create_index([("job_id", 1), ("score", -1)])
    print(f"Connected to MongoDB: {db_name}")

async def close_db():
    global client
    if client:
        client.close()

def get_db():
    return db
