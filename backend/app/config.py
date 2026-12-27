import os
from dotenv import load_dotenv
load_dotenv()
SECRET = os.getenv("JWT_SECRET", "local-demo-secret-change-me")
DB_PATH = os.getenv("DATABASE_PATH", "./twiggy.db")
ORIGINS = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]
