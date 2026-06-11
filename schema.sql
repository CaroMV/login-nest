-- ============================================================
--  login-nest - Base de datos para registro y login
-- ============================================================

DROP DATABASE IF EXISTS login_nest;
CREATE DATABASE login_nest CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE login_nest;

CREATE TABLE usuarios (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    nombre      VARCHAR(60)  NOT NULL,
    apellido    VARCHAR(60)  NOT NULL,
    email       VARCHAR(150) NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,   -- hash bcrypt, nunca texto plano
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
