"""CRUD de categorias en SQLite y consulta relacionada con productos."""

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

import seguridad
from database import obtener_conexion


router = APIRouter(prefix="/categorias", tags=["Categorías"])


class CategoriaEntrada(BaseModel):
    nombre: str = Field(min_length=2)
    descripcion: str = Field(default="", max_length=200)


@router.get("", summary="Listar categorías")
def listar_categorias():
    conexion = obtener_conexion()
    try:
        filas = conexion.execute("SELECT id, nombre, descripcion FROM categorias ORDER BY id").fetchall()
        return [dict(fila) for fila in filas]
    finally:
        conexion.close()


@router.get("/{categoria_id}/productos", summary="Listar productos de una categoría")
def productos_de_categoria(categoria_id: int):
    conexion = obtener_conexion()
    try:
        categoria = conexion.execute(
            "SELECT id, nombre, descripcion FROM categorias WHERE id = ?", (categoria_id,)
        ).fetchone()
        if categoria is None:
            raise HTTPException(status_code=404, detail="Categoría no encontrada")
        filas = conexion.execute(
            """
            SELECT p.id, p.nombre, p.precio, p.disponible
            FROM productos p JOIN categorias c ON c.id = p.categoria_id
            WHERE c.id = ? ORDER BY p.id
            """,
            (categoria_id,),
        ).fetchall()
        respuesta = dict(categoria)
        respuesta["productos"] = [{**dict(fila), "disponible": bool(fila["disponible"])} for fila in filas]
        return respuesta
    finally:
        conexion.close()


@router.get("/{categoria_id}", summary="Buscar categoría por ID")
def obtener_categoria(categoria_id: int):
    conexion = obtener_conexion()
    try:
        fila = conexion.execute(
            "SELECT id, nombre, descripcion FROM categorias WHERE id = ?", (categoria_id,)
        ).fetchone()
        if fila is None:
            raise HTTPException(status_code=404, detail="Categoría no encontrada")
        return dict(fila)
    finally:
        conexion.close()


@router.post("", status_code=status.HTTP_201_CREATED, summary="Crear categoría")
def crear_categoria(datos: CategoriaEntrada, usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    conexion = obtener_conexion()
    try:
        cursor = conexion.execute(
            "INSERT INTO categorias (nombre, descripcion) VALUES (?, ?)",
            (datos.nombre, datos.descripcion),
        )
        conexion.commit()
        categoria = {"id": cursor.lastrowid, "nombre": datos.nombre, "descripcion": datos.descripcion}
        return {"mensaje": "Categoría creada", "categoria": categoria, "creado_por": usuario["username"]}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Ya existe una categoría con ese nombre")
    finally:
        conexion.close()


@router.put("/{categoria_id}", summary="Actualizar categoría")
def actualizar_categoria(categoria_id: int, datos: CategoriaEntrada, usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    conexion = obtener_conexion()
    try:
        cursor = conexion.execute(
            "UPDATE categorias SET nombre = ?, descripcion = ? WHERE id = ?",
            (datos.nombre, datos.descripcion, categoria_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Categoría no encontrada")
        conexion.commit()
        categoria = conexion.execute(
            "SELECT id, nombre, descripcion FROM categorias WHERE id = ?", (categoria_id,)
        ).fetchone()
        return {"mensaje": "Categoría actualizada", "categoria": dict(categoria), "actualizado_por": usuario["username"]}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Ya existe una categoría con ese nombre")
    finally:
        conexion.close()


@router.delete("/{categoria_id}", summary="Eliminar categoría")
def eliminar_categoria(categoria_id: int, admin: dict = Depends(seguridad.requerir_admin)):
    conexion = obtener_conexion()
    try:
        categoria = conexion.execute(
            "SELECT id, nombre, descripcion FROM categorias WHERE id = ?", (categoria_id,)
        ).fetchone()
        if categoria is None:
            raise HTTPException(status_code=404, detail="Categoría no encontrada")
        tiene_productos = conexion.execute(
            "SELECT COUNT(*) FROM productos WHERE categoria_id = ?", (categoria_id,)
        ).fetchone()[0]
        if tiene_productos:
            raise HTTPException(
                status_code=400,
                detail="No se puede eliminar la categoría porque tiene productos asociados",
            )
        conexion.execute("DELETE FROM categorias WHERE id = ?", (categoria_id,))
        conexion.commit()
        return {"mensaje": "Categoría eliminada", "categoria": dict(categoria), "eliminado_por": admin["username"]}
    finally:
        conexion.close()
