"""Atalho para subir o servidor sem precisar lembrar do caminho do módulo."""
import os
import sys

# Permite rodar: python backend/run.py
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import uvicorn
from backend.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        reload_dirs=["backend"],
        log_level="info",
    )
