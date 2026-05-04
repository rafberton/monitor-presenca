"""
Serviço de captura de câmera.
Roda em thread dedicada; expõe o frame atual de forma thread-safe.
"""
import base64
import logging
import threading
import time
from typing import Optional

import cv2
import numpy as np

from .config import settings

logger = logging.getLogger(__name__)


class CameraService:
    def __init__(self) -> None:
        self._cap: Optional[cv2.VideoCapture] = None
        self._frame: Optional[np.ndarray]     = None
        self._lock   = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self.available = False

    # ── Ciclo de vida ────────────────────────────────────────

    def start(self) -> None:
        self._cap = cv2.VideoCapture(settings.CAMERA_INDEX)
        if not self._cap.isOpened():
            logger.error("Câmera índice %d não encontrada.", settings.CAMERA_INDEX)
            self.available = False
            return

        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH,  settings.FRAME_WIDTH)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, settings.FRAME_HEIGHT)
        self._cap.set(cv2.CAP_PROP_FPS, settings.FPS_TARGET)

        self._running  = True
        self.available = True
        self._thread   = threading.Thread(target=self._loop, daemon=True, name="camera-thread")
        self._thread.start()
        logger.info("Câmera iniciada (índice %d).", settings.CAMERA_INDEX)

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=3)
        if self._cap:
            self._cap.release()
        logger.info("Câmera encerrada.")

    # ── Captura ──────────────────────────────────────────────

    def _loop(self) -> None:
        interval = 1.0 / settings.FPS_TARGET
        while self._running:
            t0 = time.monotonic()
            if self._cap and self._cap.isOpened():
                ret, frame = self._cap.read()
                if ret:
                    with self._lock:
                        self._frame = frame
            elapsed = time.monotonic() - t0
            sleep_for = max(0.0, interval - elapsed)
            time.sleep(sleep_for)

    def get_frame(self) -> Optional[np.ndarray]:
        """Retorna uma cópia do frame atual (thread-safe)."""
        with self._lock:
            return self._frame.copy() if self._frame is not None else None

    # ── Utilitários ──────────────────────────────────────────

    @staticmethod
    def encode_jpeg(frame: np.ndarray, quality: int = 75) -> bytes:
        _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
        return buf.tobytes()

    @staticmethod
    def encode_b64(frame: np.ndarray, quality: int = 75) -> str:
        raw = CameraService.encode_jpeg(frame, quality)
        return base64.b64encode(raw).decode("utf-8")

    def save_snapshot(self, frame: np.ndarray, path: str) -> None:
        cv2.imwrite(path, frame)
