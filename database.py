"""Conexion, estructura y datos iniciales de la base SQLite de la tienda."""

import os
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = Path(os.getenv("DATABASE_PATH", BASE_DIR / "tienda.db"))


def obtener_conexion() -> sqlite3.Connection:
    """Abre una conexion SQLite apta para FastAPI y filas tipo diccionario."""
    conexion = sqlite3.connect(DATABASE_URL, check_same_thread=False)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas() -> None:
    """Crea las tablas de categorias, productos y usuarios si aun no existen."""
    conexion = obtener_conexion()
    try:
        conexion.executescript(
            """
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                descripcion TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                categoria_id INTEGER NOT NULL,
                precio REAL NOT NULL CHECK(precio > 0),
                disponible INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (categoria_id) REFERENCES categorias(id)
            );
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                password TEXT NOT NULL,
                rol TEXT NOT NULL CHECK(rol IN ('admin', 'cliente'))
            );
            """
        )
        conexion.commit()
    finally:
        conexion.close()


def sembrar_datos() -> None:
    """Inserta datos iniciales solo si las tablas estan vacias."""
    from seguridad import hashear_password

    conexion = obtener_conexion()
    try:
        if conexion.execute("SELECT COUNT(*) FROM categorias").fetchone()[0] == 0:
            conexion.executemany(
                "INSERT INTO categorias (nombre, descripcion) VALUES (?, ?)",
                [
                    ("Periféricos", "Accesorios para computador"),
                    ("Monitores", "Pantallas y visualizacion"),
                    ("Audio", "Audifonos y dispositivos de sonido"),
                ],
            )
        if conexion.execute("SELECT COUNT(*) FROM productos").fetchone()[0] == 0:
            conexion.executemany(
                "INSERT INTO productos (nombre, categoria_id, precio, disponible) VALUES (?, ?, ?, ?)",
                [
                    ("Teclado mecánico", 1, 250000, True),
                    ("Mouse gamer", 1, 120000, True),
                    ("Monitor de 24 pulgadas", 2, 680000, False),
                    ("Audífonos Asus", 3, 80000, True),
                ],
            )
        if conexion.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
            conexion.executemany(
                "INSERT INTO usuarios (username, nombre, password, rol) VALUES (?, ?, ?, ?)",
                [
                    ("admin@tienda.com", "Administrador", hashear_password("admin123"), "admin"),
                    ("ana@tienda.com", "Ana Cliente", hashear_password("ana123"), "cliente"),
                    ("admin", "Administrador", hashear_password("admin123"), "admin"),
                    ("ana", "Ana Cliente", hashear_password("ana123"), "cliente"),
                ],
            )
        conexion.commit()
    finally:
        conexion.close()
