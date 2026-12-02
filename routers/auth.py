"""Rutas para iniciar sesion, registrar usuarios y consultar el usuario actual."""

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

import seguridad
from database import obtener_conexion


router = APIRouter(prefix="/auth", tags=["Autenticacion"])


class RegistroEntrada(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    nombre: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=6)


@router.post("/login", summary="Iniciar sesion y obtener token")
def login(datos: OAuth2PasswordRequestForm = Depends()):
    usuario = seguridad.buscar_usuario(datos.username)
    if usuario is None or not seguridad.verificar_password(
        datos.password, usuario["password"]
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contrasena incorrectos",
        )

    token = seguridad.crear_token(usuario["username"])
    return {"access_token": token, "token_type": "bearer"}


@router.post(
    "/registro",
    status_code=status.HTTP_201_CREATED,
    summary="Registrar usuario cliente",
)
def registrar_usuario(datos: RegistroEntrada):
    conexion = obtener_conexion()
    try:
        cursor = conexion.execute(
            "INSERT INTO usuarios (username, nombre, password, rol) VALUES (?, ?, ?, ?)",
            (datos.username, datos.nombre, seguridad.hashear_password(datos.password), "cliente"),
        )
        conexion.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="El usuario ya existe")
    finally:
        conexion.close()

    return {
        "mensaje": "Usuario registrado",
        "usuario": {
            "id": cursor.lastrowid,
            "username": datos.username,
            "nombre": datos.nombre,
            "rol": "cliente",
        },
    }


@router.get("/yo", summary="Consultar el usuario del token")
def quien_soy(usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    return {
        "username": usuario["username"],
        "nombre": usuario["nombre"],
        "rol": usuario["rol"],
    }
