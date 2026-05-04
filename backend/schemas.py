from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


# ── Usuários ────────────────────────────────────────────────

class UsuarioCreate(BaseModel):
    nome: str


class UsuarioResponse(BaseModel):
    id: int
    nome: str
    criado_em: datetime
    ativo: bool

    model_config = {"from_attributes": True}


# ── Logs ─────────────────────────────────────────────────────

class LogResponse(BaseModel):
    id: int
    timestamp: datetime
    status: str
    usuario_id: Optional[int]
    confianca: float
    usuario_nome: Optional[str] = None

    model_config = {"from_attributes": True}


# ── Snapshots ────────────────────────────────────────────────

class SnapshotResponse(BaseModel):
    id: int
    caminho_imagem: str
    timestamp: datetime
    usuario_id: Optional[int]
    usuario_nome: Optional[str] = None

    model_config = {"from_attributes": True}


# ── WebSocket ────────────────────────────────────────────────

class FaceInfo(BaseModel):
    name: str
    user_id: Optional[int]
    confidence: float
    location: dict   # top, right, bottom, left


class DetectionResult(BaseModel):
    status: str      # identificado | desconhecido | ausente
    faces: List[FaceInfo]
    timestamp: str


# ── Estatísticas ─────────────────────────────────────────────

class TimelinePoint(BaseModel):
    hora: str
    identificados: int
    desconhecidos: int
    ausentes: int


class UserPresence(BaseModel):
    nome: str
    minutos: float


class StatsResponse(BaseModel):
    timeline: List[TimelinePoint]
    presenca_por_usuario: List[UserPresence]
    total_hoje: int
    usuarios_ativos: int
    total_snapshots: int = 0
