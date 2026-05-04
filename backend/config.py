import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent.parent

# Carrega backend/.env automaticamente
load_dotenv(BASE_DIR / "backend" / ".env")


class Settings:
    # ── Banco de Dados ──────────────────────────────────────
    DB_HOST: str     = os.getenv("DB_HOST",     "localhost")
    DB_USER: str     = os.getenv("DB_USER",     "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_NAME: str     = os.getenv("DB_NAME",     "presenca_db")
    DB_PORT: int     = int(os.getenv("DB_PORT", "3306"))

    # ── Câmera ──────────────────────────────────────────────
    CAMERA_INDEX: int  = int(os.getenv("CAMERA_INDEX", "0"))
    FRAME_WIDTH: int   = 640
    FRAME_HEIGHT: int  = 480
    FPS_TARGET: int    = 20  # frames exibidos por segundo

    # ── Reconhecimento Facial ────────────────────────────────
    # Distância máxima aceita como "conhecido" (menor = mais restrito)
    CONFIDENCE_THRESHOLD: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.55"))
    # A cada quantos frames executar a detecção (evita sobrecarga)
    DETECT_EVERY_N_FRAMES: int  = 3

    # ── Armazenamento ────────────────────────────────────────
    SNAPSHOT_DIR: str = str(BASE_DIR / "snapshots")
    LOG_DIR: str      = str(BASE_DIR / "logs")

    # ── Servidor ─────────────────────────────────────────────
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))

    # Intervalo mínimo (segundos) entre logs do mesmo status para o mesmo usuário
    LOG_THROTTLE_SECONDS: int = 5


settings = Settings()
