"""
Endpoints de consulta e exportação de logs.
"""
import csv
import io
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Log, Usuario
from ..schemas import LogResponse

router = APIRouter(prefix="/logs", tags=["Logs"])


# ── Listar ────────────────────────────────────────────────────

@router.get("/", response_model=List[LogResponse])
def listar_logs(
    limit:       int           = Query(100, ge=1, le=1000),
    offset:      int           = Query(0,   ge=0),
    status:      Optional[str] = Query(None),
    usuario_id:  Optional[int] = Query(None),
    data_inicio: Optional[str] = Query(None, description="YYYY-MM-DD"),
    data_fim:    Optional[str] = Query(None, description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    q = db.query(Log).options(joinedload(Log.usuario)).order_by(desc(Log.timestamp))

    if status:
        q = q.filter(Log.status == status)
    if usuario_id is not None:
        q = q.filter(Log.usuario_id == usuario_id)
    if data_inicio:
        q = q.filter(Log.timestamp >= datetime.strptime(data_inicio, "%Y-%m-%d"))
    if data_fim:
        fim = datetime.strptime(data_fim, "%Y-%m-%d") + timedelta(days=1)
        q = q.filter(Log.timestamp < fim)

    logs = q.offset(offset).limit(limit).all()

    result = []
    for log in logs:
        result.append(
            LogResponse(
                id=log.id,
                timestamp=log.timestamp,
                status=log.status,
                usuario_id=log.usuario_id,
                confianca=log.confianca,
                usuario_nome=log.usuario.nome if log.usuario else None,
            )
        )
    return result


# ── Exportar CSV ──────────────────────────────────────────────

@router.get("/exportar-csv")
def exportar_csv(
    data_inicio: Optional[str] = Query(None, description="YYYY-MM-DD"),
    data_fim:    Optional[str] = Query(None, description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    q = db.query(Log).options(joinedload(Log.usuario)).order_by(desc(Log.timestamp))

    if data_inicio:
        q = q.filter(Log.timestamp >= datetime.strptime(data_inicio, "%Y-%m-%d"))
    if data_fim:
        fim = datetime.strptime(data_fim, "%Y-%m-%d") + timedelta(days=1)
        q = q.filter(Log.timestamp < fim)

    logs = q.all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "timestamp", "status", "usuario_id", "usuario_nome", "confianca"])
    for log in logs:
        writer.writerow([
            log.id,
            log.timestamp.isoformat(),
            log.status,
            log.usuario_id or "",
            log.usuario.nome if log.usuario else "",
            f"{log.confianca:.4f}",
        ])

    output.seek(0)
    filename = f"logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
