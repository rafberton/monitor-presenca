"""
Endpoints de gerenciamento de snapshots.
"""
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Snapshot
from ..schemas import SnapshotResponse

router = APIRouter(prefix="/snapshots", tags=["Snapshots"])


@router.get("/", response_model=List[SnapshotResponse])
def listar_snapshots(
    limit:      int           = Query(50, ge=1, le=200),
    offset:     int           = Query(0,  ge=0),
    usuario_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Snapshot).options(joinedload(Snapshot.usuario)).order_by(desc(Snapshot.timestamp))
    if usuario_id is not None:
        q = q.filter(Snapshot.usuario_id == usuario_id)

    snaps = q.offset(offset).limit(limit).all()
    return [
        SnapshotResponse(
            id=s.id,
            caminho_imagem=s.caminho_imagem,
            timestamp=s.timestamp,
            usuario_id=s.usuario_id,
            usuario_nome=s.usuario.nome if s.usuario else None,
        )
        for s in snaps
    ]


@router.get("/{snapshot_id}/imagem")
def obter_imagem(snapshot_id: int, db: Session = Depends(get_db)):
    snap = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snap:
        raise HTTPException(status_code=404, detail="Snapshot não encontrado.")

    path = Path(snap.caminho_imagem)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Arquivo de imagem não encontrado.")

    return FileResponse(str(path), media_type="image/jpeg")


@router.delete("/{snapshot_id}", status_code=204)
def deletar_snapshot(snapshot_id: int, db: Session = Depends(get_db)):
    snap = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snap:
        raise HTTPException(status_code=404, detail="Snapshot não encontrado.")

    path = Path(snap.caminho_imagem)
    if path.exists():
        path.unlink()

    db.delete(snap)
    db.commit()
