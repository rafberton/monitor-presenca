from datetime import datetime
from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey,
    Integer, String, Text, func,
)
from sqlalchemy.orm import relationship
from .database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id        = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nome      = Column(String(255), nullable=False)
    embedding = Column(Text, nullable=True)          # JSON com vetor 128-D
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    ativo     = Column(Boolean, default=True, nullable=False)

    logs      = relationship("Log",      back_populates="usuario")
    snapshots = relationship("Snapshot", back_populates="usuario")


class Log(Base):
    __tablename__ = "logs"

    id         = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp  = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    status     = Column(String(50), nullable=False)   # identificado | desconhecido | ausente
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    confianca  = Column(Float, default=0.0, nullable=False)

    usuario = relationship("Usuario", back_populates="logs")


class Snapshot(Base):
    __tablename__ = "snapshots"

    id             = Column(Integer, primary_key=True, index=True, autoincrement=True)
    caminho_imagem = Column(String(500), nullable=False)
    timestamp      = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    usuario_id     = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)

    usuario = relationship("Usuario", back_populates="snapshots")
