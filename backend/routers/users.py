"""
Endpoints de gerenciamento de usuários e cadastro facial.
"""
import asyncio
import json
import logging
from typing import List

import cv2
import numpy as np
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Usuario
from ..schemas import UsuarioCreate, UsuarioResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/usuarios", tags=["Usuários"])


def _get_face_service():
    from ..main import face_service
    return face_service


def _get_camera_service():
    from ..main import camera_service
    return camera_service


# ── Listar ────────────────────────────────────────────────────

@router.get("/", response_model=List[UsuarioResponse])
def listar_usuarios(db: Session = Depends(get_db)):
    return db.query(Usuario).filter(Usuario.ativo == True).order_by(Usuario.nome).all()


# ── Criar com imagem enviada via upload ───────────────────────

@router.post("/cadastrar-imagem", response_model=UsuarioResponse, status_code=201)
async def cadastrar_por_imagem(
    nome: str = Form(...),
    imagens: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    """
    Cadastra um usuário enviando 1 ou mais imagens (JPEG/PNG).
    Extrai os embeddings, calcula a média e salva no banco.
    """
    svc = _get_face_service()
    encodings = []

    for upload in imagens:
        raw   = await upload.read()
        arr   = np.frombuffer(raw, np.uint8)
        frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if frame is None:
            continue
        loop = asyncio.get_running_loop()
        enc = await loop.run_in_executor(svc.executor, svc.extract_encoding, frame)
        if enc:
            encodings.append(enc)

    if not encodings:
        raise HTTPException(
            status_code=422,
            detail="Nenhum rosto detectado nas imagens enviadas.",
        )

    avg_enc = svc.average_encodings(encodings)

    usuario = Usuario(nome=nome, embedding=json.dumps(avg_enc))
    db.add(usuario)
    db.commit()
    db.refresh(usuario)

    svc.add_face(usuario.id, usuario.nome, avg_enc)
    logger.info("Usuário '%s' cadastrado (id=%d).", nome, usuario.id)
    return usuario


# ── Cadastrar capturando frames da câmera ─────────────────────

@router.post("/cadastrar-camera", response_model=UsuarioResponse, status_code=201)
def cadastrar_por_camera(
    payload: UsuarioCreate,
    db: Session = Depends(get_db),
):
    """
    Cadastra um usuário usando frames capturados ao vivo pela câmera.
    Tenta capturar 5 frames com rosto detectado.
    """
    cam_svc  = _get_camera_service()
    face_svc = _get_face_service()

    if not cam_svc.available:
        raise HTTPException(status_code=503, detail="Câmera não disponível.")

    import time
    encodings = []
    attempts  = 0

    while len(encodings) < 5 and attempts < 30:
        frame = cam_svc.get_frame()
        if frame is not None:
            future = face_svc.executor.submit(face_svc.extract_encoding, frame)
            enc = future.result(timeout=10.0)
            if enc:
                encodings.append(enc)
        attempts += 1
        time.sleep(0.15)

    if not encodings:
        raise HTTPException(
            status_code=422,
            detail="Nenhum rosto detectado pela câmera. Posicione-se em frente à câmera.",
        )

    avg_enc = face_svc.average_encodings(encodings)

    usuario = Usuario(nome=payload.nome, embedding=json.dumps(avg_enc))
    db.add(usuario)
    db.commit()
    db.refresh(usuario)

    face_svc.add_face(usuario.id, usuario.nome, avg_enc)
    logger.info("Usuário '%s' cadastrado via câmera (id=%d).", payload.nome, usuario.id)
    return usuario


# ── Desativar ─────────────────────────────────────────────────

@router.delete("/{usuario_id}", status_code=204)
def desativar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    usuario.ativo = False
    db.commit()

    _get_face_service().remove_face(usuario_id)
    logger.info("Usuário id=%d desativado.", usuario_id)
