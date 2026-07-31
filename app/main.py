import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager

# Ensure project root is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base, SessionLocal
from app.api.v1 import api_v1_router
from app.api.v1.patterns import seed_patterns

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ai_agent_factory")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database...")
    try:
        # Attempt to auto-create MySQL database if it doesn't exist yet
        try:
            import pymysql
            conn = pymysql.connect(
                host=settings.MYSQL_HOST,
                user=settings.MYSQL_USER,
                password=settings.MYSQL_PASSWORD,
                port=settings.MYSQL_PORT
            )
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{settings.MYSQL_DATABASE}`")
            cursor.close()
            conn.close()
            logger.info(f"Database `{settings.MYSQL_DATABASE}` verified/created.")
        except Exception as err:
            logger.warning(f"Database pre-creation check warning: {err}")

        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized successfully.")
        
        # Seed canonical patterns into DB
        db = SessionLocal()
        try:
            seed_patterns(db)
            logger.info("Canonical pattern KB seeded successfully.")
        except Exception as e:
            logger.warning(f"Could not seed pattern KB on startup: {e}")
        finally:
            db.close()

    except Exception as e:
        logger.error(f"Failed to connect or create MySQL database tables: {e}")
        logger.info("Ensure MySQL service is running and credentials in .env are correct.")
    
    yield

app = FastAPI(
    title=settings.APP_NAME,
    description="Backend AI Agent Factory system in FastAPI with SQLAlchemy and MySQL integration.",
    version="2.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(api_v1_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "system": settings.APP_NAME,
        "status": "running",
        "docs": "/docs",
        "api_v1": settings.API_V1_STR
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "MySQL (SQLAlchemy)",
        "version": "2.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
