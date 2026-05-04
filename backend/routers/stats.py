"""
Endpoints de estatísticas para o dashboard.
"""
from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import func, and_
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Log, Snapshot, Usuario
from ..schemas import StatsResponse, TimelinePoint, UserPresence

router = APIRouter(prefix="/stats", tags=["Estatísticas"])


@router.get("/", response_model=StatsResponse)
def obter_stats(db: Session = Depends(get_db)):
    agora = datetime.now()
    inicio_hoje = agora.replace(hour=0, minute=0, second=0, microsecond=0)
    inicio_janela = agora - timedelta(hours=24)

    # ── Timeline das últimas 24 horas (agrupado por hora) ───
    timeline: List[TimelinePoint] = []
    for i in range(24):
        hora_ini = inicio_janela + timedelta(hours=i)
        hora_fim = hora_ini + timedelta(hours=1)

        def _count(status: str) -> int:
            return db.query(func.count(Log.id)).filter(
                and_(
                    Log.timestamp >= hora_ini,
                    Log.timestamp < hora_fim,
                    Log.status == status,
                )
            ).scalar() or 0

        timeline.append(
            TimelinePoint(
                hora=hora_ini.strftime("%H:%M"),
                identificados=_count("identificado"),
                desconhecidos=_count("desconhecido"),
                ausentes=_count("ausente"),
            )
        )

    # ── Presença por usuário hoje (em minutos) ───────────────
    # Cada log "identificado" representa ~5 segundos (LOG_THROTTLE_SECONDS)
    from ..config import settings
    secs_per_log = settings.LOG_THROTTLE_SECONDS

    usuarios_rows = (
        db.query(Usuario.nome, func.count(Log.id).label("cnt"))
        .join(Log, Log.usuario_id == Usuario.id)
        .filter(
            and_(
                Log.timestamp >= inicio_hoje,
                Log.status == "identificado",
            )
        )
        .group_by(Usuario.nome)
        .order_by(func.count(Log.id).desc())
        .limit(10)
        .all()
    )

    presenca = [
        UserPresence(nome=row.nome, minutos=round(row.cnt * secs_per_log / 60, 1))
        for row in usuarios_rows
    ]

    # ── Totais ────────────────────────────────────────────────
    total_hoje = db.query(func.count(Log.id)).filter(
        Log.timestamp >= inicio_hoje
    ).scalar() or 0

    usuarios_ativos = db.query(func.count(Usuario.id)).filter(
        Usuario.ativo == True
    ).scalar() or 0

    total_snapshots = db.query(func.count(Snapshot.id)).scalar() or 0

    return StatsResponse(
        timeline=timeline,
        presenca_por_usuario=presenca,
        total_hoje=total_hoje,
        usuarios_ativos=usuarios_ativos,
        total_snapshots=total_snapshots,
    )
