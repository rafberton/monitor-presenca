"""
Serviço de detecção e reconhecimento facial.
Thread-safe: pode ser chamado a partir de executores (run_in_executor).
"""
import concurrent.futures
import json
import logging
import threading
from typing import Dict, List, Optional, Tuple

import cv2
import face_recognition
import numpy as np

from .config import settings

logger = logging.getLogger(__name__)


class FaceRecognitionService:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._dlib_executor = concurrent.futures.ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="dlib-worker"
        )
        self._encodings: List[np.ndarray] = []
        self._names: List[str]            = []
        self._ids: List[int]              = []

    @property
    def executor(self) -> concurrent.futures.ThreadPoolExecutor:
        return self._dlib_executor

    # ── Carregamento ────────────────────────────────────────

    def load_from_db(self) -> None:
        """Carrega todos os embeddings do banco de dados."""
        from .database import SessionLocal
        from .models import Usuario

        db = SessionLocal()
        try:
            usuarios = db.query(Usuario).filter(
                Usuario.ativo == True, Usuario.embedding.isnot(None)
            ).all()

            encodings, names, ids = [], [], []
            for u in usuarios:
                try:
                    enc = np.array(json.loads(u.embedding), dtype=np.float64)
                    encodings.append(enc)
                    names.append(u.nome)
                    ids.append(u.id)
                except Exception:
                    logger.warning("Embedding inválido para usuário %s (id=%s).", u.nome, u.id)

            with self._lock:
                self._encodings = encodings
                self._names     = names
                self._ids       = ids

            logger.info("Carregados %d rostos conhecidos.", len(encodings))
        finally:
            db.close()

    # ── Detecção e Reconhecimento ────────────────────────────

    def detect_and_recognize(self, frame: np.ndarray) -> Dict:
        """
        Detecta e reconhece rostos em um frame BGR.
        Retorna dict compatível com DetectionResult.
        """
        # Reduz para 1/4 do tamanho para processar mais rápido
        small = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb   = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

        locations = face_recognition.face_locations(rgb, model="hog")
        encodings = face_recognition.face_encodings(rgb, locations)

        faces = []
        for encoding, location in zip(encodings, locations):
            name, user_id, confidence = self._match(encoding)

            top, right, bottom, left = [v * 4 for v in location]

            faces.append({
                "name":       name,
                "user_id":    user_id,
                "confidence": round(confidence, 4),
                "location":   {"top": top, "right": right, "bottom": bottom, "left": left},
            })

        if not faces:
            status = "ausente"
        elif any(f["user_id"] is not None for f in faces):
            status = "identificado"
        else:
            status = "desconhecido"

        return {"status": status, "faces": faces}

    def _match(self, encoding: np.ndarray) -> Tuple[str, Optional[int], float]:
        with self._lock:
            if not self._encodings:
                return "Desconhecido", None, 0.0

            distances   = face_recognition.face_distance(self._encodings, encoding)
            best_idx    = int(np.argmin(distances))
            best_dist   = float(distances[best_idx])
            confidence  = max(0.0, 1.0 - best_dist)

            if best_dist <= settings.CONFIDENCE_THRESHOLD:
                return self._names[best_idx], self._ids[best_idx], confidence

        return "Desconhecido", None, confidence

    # ── Cadastro ─────────────────────────────────────────────

    def extract_encoding(self, image_bgr: np.ndarray) -> Optional[List[float]]:
        """Extrai o primeiro embedding facial encontrado na imagem."""
        rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        encodings = face_recognition.face_encodings(rgb)
        return encodings[0].tolist() if encodings else None

    def average_encodings(self, encodings_list: List[List[float]]) -> List[float]:
        """Média de múltiplos embeddings (melhora a robustez)."""
        arr = np.array(encodings_list, dtype=np.float64)
        return arr.mean(axis=0).tolist()

    def add_face(self, user_id: int, name: str, encoding: List[float]) -> None:
        with self._lock:
            self._encodings.append(np.array(encoding, dtype=np.float64))
            self._names.append(name)
            self._ids.append(user_id)

    def remove_face(self, user_id: int) -> None:
        with self._lock:
            if user_id in self._ids:
                idx = self._ids.index(user_id)
                self._encodings.pop(idx)
                self._names.pop(idx)
                self._ids.pop(idx)

    # ── Anotação Visual ──────────────────────────────────────

    @staticmethod
    def annotate_frame(frame: np.ndarray, detection: Dict) -> np.ndarray:
        """Desenha bounding boxes e labels no frame."""
        annotated = frame.copy()

        for face in detection.get("faces", []):
            loc = face["location"]
            top, right, bottom, left = loc["top"], loc["right"], loc["bottom"], loc["left"]
            known = face["user_id"] is not None

            color  = (0, 200, 0) if known else (0, 0, 220)
            label  = f"{face['name']} {face['confidence']*100:.1f}%" if known else "Desconhecido"

            cv2.rectangle(annotated, (left, top), (right, bottom), color, 2)
            cv2.rectangle(annotated, (left, bottom - 28), (right, bottom), color, cv2.FILLED)
            cv2.putText(
                annotated, label,
                (left + 6, bottom - 8),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1,
            )

        return annotated
