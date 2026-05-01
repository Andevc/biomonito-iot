import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB: str = os.getenv("MONGO_DB", "biomonitor")

    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))

    FLASK_SECRET: str = os.getenv("FLASK_SECRET", "dev-secret")
    FLASK_DEBUG: bool = os.getenv("FLASK_DEBUG", "true").lower() == "true"

    STREAM_KEY: str = os.getenv("STREAM_KEY", "biomonitor:stream")
    STREAM_GROUP: str = os.getenv("STREAM_GROUP", "biomonitor-consumers")

    SIMULATION_PATIENTS: int = int(os.getenv("SIMULATION_PATIENTS", 5))
    SIMULATION_HZ: float = float(os.getenv("SIMULATION_HZ", 1))


settings = Settings()
