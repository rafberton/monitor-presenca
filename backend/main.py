"""
Ponto de entrada da aplicação FastAPI.
Gerencia o ciclo de vida da câmera, detecção facial e WebSocket.
"""
import asyncio
import json
import logging
import os
import time
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from .camera_service import CameraService
from .config import settings
from .database import SessionLocal, engine
from .face_service import FaceRecognitionService
from .models import Base, Log, Snapshot

# ── Setup ────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger(__name__)

Path(settings.SNAPSHOT_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.LOG_DIR).mkdir(parents=True, exist_ok=True)

# Serviços (globais para roteadores importarem)
face_service   = FaceRecognitionService()
camera_service = CameraService()

# Estado compartilhado do pipeline
_latest_frame:     Optional[object] = None   # np.ndarray
_latest_annotated: Optional[object] = None
_latest_detection: Dict              = {"status": "ausente", "faces": []}
_ws_clients: Set[WebSocket]          = set()


# ── Ciclo de vida ─────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    face_service.load_from_db()
    camera_service.start()

    task = asyncio.create_task(_detection_loop())
    logger.info("Pipeline de detecção iniciado.")

    yield

    task.cancel()
    camera_service.stop()
    logger.info("Servidor encerrado.")


app = FastAPI(
    title="Sistema de Monitoramento de Presença",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Pipeline de detecção ─────────────────────────────────────

async def _detection_loop() -> None:
    """
    Loop assíncrono que captura frames, executa reconhecimento facial
    (em executor para não bloquear o event loop) e persiste logs.
    """
    global _latest_frame, _latest_annotated, _latest_detection

    loop            = asyncio.get_event_loop()
    frame_count     = 0
    last_log_time: Dict[str, float] = {}   # key = status:user_id
    last_snapshot   = 0.0
    snapshot_interval = 30  # salva snapshot a cada 30 s quando rosto detectado

    while True:
        try:
            frame = camera_service.get_frame()
            if frame is None:
                await asyncio.sleep(0.05)
                continue

            _latest_frame = frame
            frame_count  += 1

            if frame_count % settings.DETECT_EVERY_N_FRAMES == 0:
                detection = await loop.run_in_executor(
                    face_service.executor, face_service.detect_and_recognize, frame
                )
                _latest_detection = detection
                _save_log_throttled(detection, last_log_time)

                # Snapshot periódico quando há rosto
                now = time.time()
                if detection["faces"] and (now - last_snapshot) >= snapshot_interval:
                    await loop.run_in_executor(None, _save_snapshot, frame, detection)
                    last_snapshot = now

            annotated = await loop.run_in_executor(
                None, face_service.annotate_frame, frame, _latest_detection
            )
            _latest_annotated = annotated

            await _broadcast()
            await asyncio.sleep(1.0 / settings.FPS_TARGET)

        except asyncio.CancelledError:
            break
        except Exception as exc:
            logger.exception("Erro no pipeline: %s", exc)
            await asyncio.sleep(1)


def _save_log_throttled(detection: Dict, last_log_time: Dict) -> None:
    """Persiste log apenas se passou o intervalo mínimo para aquele estado."""
    now  = time.time()
    status   = detection["status"]
    faces    = detection["faces"]

    if not faces:
        key = f"{status}:none"
        if now - last_log_time.get(key, 0) >= settings.LOG_THROTTLE_SECONDS:
            _insert_log(status, None, 0.0)
            last_log_time[key] = now
        return

    for face in faces:
        uid  = face.get("user_id")
        conf = face.get("confidence", 0.0)
        key  = f"{status}:{uid}"
        if now - last_log_time.get(key, 0) >= settings.LOG_THROTTLE_SECONDS:
            _insert_log(status, uid, conf)
            last_log_time[key] = now


def _insert_log(status: str, usuario_id: Optional[int], confianca: float) -> None:
    db = SessionLocal()
    try:
        db.add(Log(status=status, usuario_id=usuario_id, confianca=confianca))
        db.commit()
    except Exception as exc:
        logger.error("Erro ao salvar log: %s", exc)
        db.rollback()
    finally:
        db.close()


def _save_snapshot(frame, detection: Dict) -> None:
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = str(Path(settings.SNAPSHOT_DIR) / f"snap_{ts}.jpg")
    camera_service.save_snapshot(frame, path)

    uid = None
    faces = detection.get("faces", [])
    if faces and faces[0].get("user_id"):
        uid = faces[0]["user_id"]

    db = SessionLocal()
    try:
        db.add(Snapshot(caminho_imagem=path, usuario_id=uid))
        db.commit()
    except Exception as exc:
        logger.error("Erro ao salvar snapshot: %s", exc)
        db.rollback()
    finally:
        db.close()


# ── WebSocket broadcast ──────────────────────────────────────

async def _broadcast() -> None:
    if not _ws_clients or _latest_annotated is None:
        return

    b64 = camera_service.encode_b64(_latest_annotated)
    msg = json.dumps({
        "frame":     b64,
        "detection": _latest_detection,
        "timestamp": datetime.now().isoformat(),
    })

    dead = set()
    for ws in list(_ws_clients):
        try:
            await ws.send_text(msg)
        except Exception:
            dead.add(ws)

    _ws_clients.difference_update(dead)


@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket) -> None:
    await websocket.accept()
    _ws_clients.add(websocket)
    logger.info("WebSocket conectado. Total: %d", len(_ws_clients))
    try:
        while True:
            # Mantém conexão aberta; dados são empurrados via broadcast
            await asyncio.sleep(30)
    except WebSocketDisconnect:
        pass
    finally:
        _ws_clients.discard(websocket)
        logger.info("WebSocket desconectado. Total: %d", len(_ws_clients))


# ── Roteadores ────────────────────────────────────────────────

from .routers import users, logs, snapshots, stats  # noqa: E402

app.include_router(users.router)
app.include_router(logs.router)
app.include_router(snapshots.router)
app.include_router(stats.router)


# ── Healthcheck (deve ficar ANTES do mount estático) ─────────

@app.get("/health", tags=["Sistema"])
def health():
    return {
        "status":   "ok",
        "camera":   camera_service.available,
        "usuarios": len(face_service._ids),
        "clientes": len(_ws_clients),
    }


# ── Frontend estático (mount "/" deve ser o ÚLTIMO) ───────────

_frontend_dir = Path(__file__).parent.parent / "frontend"
if _frontend_dir.exists():
    app.mount("/", StaticFiles(directory=str(_frontend_dir), html=True), name="frontend")
