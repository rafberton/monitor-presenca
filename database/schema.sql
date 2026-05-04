-- ============================================================
-- Sistema de Monitoramento de Presença
-- Script SQL para criação do banco de dados
-- Compatível com MySQL Workbench
-- ============================================================

CREATE DATABASE IF NOT EXISTS presenca_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE presenca_db;

-- ------------------------------------------------------------
-- Tabela: usuarios
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS usuarios (
    id          INT           NOT NULL AUTO_INCREMENT,
    nome        VARCHAR(255)  NOT NULL,
    embedding   LONGTEXT      NULL COMMENT 'JSON array com o vetor de embedding facial (128 dimensões)',
    criado_em   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ativo       TINYINT(1)    NOT NULL DEFAULT 1,
    PRIMARY KEY (id),
    INDEX idx_usuarios_nome (nome),
    INDEX idx_usuarios_ativo (ativo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Tabela: logs
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS logs (
    id          INT           NOT NULL AUTO_INCREMENT,
    timestamp   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status      VARCHAR(50)   NOT NULL COMMENT 'identificado | desconhecido | ausente',
    usuario_id  INT           NULL,
    confianca   FLOAT         NOT NULL DEFAULT 0.0,
    PRIMARY KEY (id),
    CONSTRAINT fk_logs_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX idx_logs_timestamp   (timestamp),
    INDEX idx_logs_usuario_id  (usuario_id),
    INDEX idx_logs_status      (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Tabela: snapshots
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS snapshots (
    id              INT           NOT NULL AUTO_INCREMENT,
    caminho_imagem  VARCHAR(500)  NOT NULL,
    timestamp       DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario_id      INT           NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_snapshots_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX idx_snapshots_timestamp  (timestamp),
    INDEX idx_snapshots_usuario_id (usuario_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Dados de exemplo (opcional — remova se não quiser)
-- ------------------------------------------------------------
-- INSERT INTO usuarios (nome) VALUES ('Admin');
