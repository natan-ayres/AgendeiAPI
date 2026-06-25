import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )
    EMAIL_ADMIN: str = os.getenv("EMAIL_ADMIN", "")
    SENHA_ADMIN: str = os.getenv("SENHA_ADMIN", "")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./app.db")


settings = Settings()


# Validação obrigatória no import: a aplicação falha rápido se faltar uma
# variável crítica, em vez de quebrar mais tarde numa requisição.
if not settings.JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY não foi configurada no .env")

if not settings.EMAIL_ADMIN:
    raise RuntimeError("EMAIL_ADMIN não foi configurado no .env")

if not settings.SENHA_ADMIN:
    raise RuntimeError("SENHA_ADMIN não foi configurada no .env")
