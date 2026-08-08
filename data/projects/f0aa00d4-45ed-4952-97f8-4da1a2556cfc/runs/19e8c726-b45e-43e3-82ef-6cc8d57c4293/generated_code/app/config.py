# Generated Config Module
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Spec2Code Generated App"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = "sqlite:///./app.db"
    JWT_SECRET: str = "super_secret_jwt_key_spec2code"
    JWT_ALGORITHM: str = "HS256"

settings = Settings()
