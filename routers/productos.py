"""CRUD de productos persistido en SQLite."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

import seguridad
from database import obtener_conexion


router = APIRouter(prefix="/productos", tags=["Productos"])


class ProductoEntrada(BaseModel):
    nombre: str = Field(min_length=2)
    categoria_id: int = Field(gt=0)
    precio: float = Field(gt=0)
    disponible: bool = True


def producto_a_dict(fila) -> dict:
    producto = dict(fila)
    producto["disponible"] = bool(producto["disponible"])
    return producto


def categoria_existe(conexion, categoria_id: int) -> bool:
    fila = conexion.execute("SELECT id FROM categorias WHERE id = ?", (categoria_id,)).fetchone()
    return fila is not None


def producto_por_id(conexion, producto_id: int) -> dict | None:
    fila = conexion.execute(
        """
        SELECT p.id, p.nombre, p.categoria_id, c.nombre AS categoria,
               p.precio, p.disponible
        FROM productos p JOIN categorias c ON c.id = p.categoria_id
        WHERE p.id = ?
        """,
        (producto_id,),
    ).fetchone()
    return producto_a_dict(fila) if fila else None


@router.get("", summary="Listar productos")
def listar_productos():
    conexion = obtener_conexion()
    try:
        filas = conexion.execute(
            """
            SELECT p.id, p.nombre, p.categoria_id, c.nombre AS categoria,
                   p.precio, p.disponible
            FROM productos p JOIN categorias c ON c.id = p.categoria_id
            ORDER BY p.id
            """
        ).fetchall()
        return [producto_a_dict(fila) for fila in filas]
    finally:
        conexion.close()


@router.get("/buscar", summary="Buscar productos por nombre")
def buscar_productos(nombre: str = Query(min_length=1)):
    conexion = obtener_conexion()
    try:
        filas = conexion.execute(
            """
            SELECT p.id, p.nombre, p.categoria_id, c.nombre AS categoria,
                   p.precio, p.disponible
            FROM productos p JOIN categorias c ON c.id = p.categoria_id
            WHERE LOWER(p.nombre) LIKE LOWER(?)
            ORDER BY p.id
            """,
            (f"%{nombre}%",),
        ).fetchall()
        return [producto_a_dict(fila) for fila in filas]
    finally:
        conexion.close()


@router.get("/{producto_id}", summary="Buscar producto por ID")
def obtener_producto(producto_id: int):
    conexion = obtener_conexion()
    try:
        producto = producto_por_id(conexion, producto_id)
        if producto is None:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        return producto
    finally:
        conexion.close()


@router.post("", status_code=status.HTTP_201_CREATED, summary="Crear producto")
def crear_producto(datos: ProductoEntrada, usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    conexion = obtener_conexion()
    try:
        if not categoria_existe(conexion, datos.categoria_id):
            raise HTTPException(status_code=400, detail="La categoría indicada no existe")
        cursor = conexion.execute(
            "INSERT INTO productos (nombre, categoria_id, precio, disponible) VALUES (?, ?, ?, ?)",
            (datos.nombre, datos.categoria_id, datos.precio, datos.disponible),
        )
        conexion.commit()
        return {
            "mensaje": "Producto creado",
            "producto": producto_por_id(conexion, cursor.lastrowid),
            "creado_por": usuario["username"],
        }
    finally:
        conexion.close()


@router.put("/{producto_id}", summary="Actualizar producto")
def actualizar_producto(producto_id: int, datos: ProductoEntrada, usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    conexion = obtener_conexion()
    try:
        if not categoria_existe(conexion, datos.categoria_id):
            raise HTTPException(status_code=400, detail="La categoría indicada no existe")
        cursor = conexion.execute(
            """
            UPDATE productos SET nombre = ?, categoria_id = ?, precio = ?, disponible = ?
            WHERE id = ?
            """,
            (datos.nombre, datos.categoria_id, datos.precio, datos.disponible, producto_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        conexion.commit()
        return {
            "mensaje": "Producto actualizado",
            "producto": producto_por_id(conexion, producto_id),
            "actualizado_por": usuario["username"],
        }
    finally:
        conexion.close()


@router.delete("/{producto_id}", summary="Eliminar producto")
def eliminar_producto(producto_id: int, admin: dict = Depends(seguridad.requerir_admin)):
    conexion = obtener_conexion()
    try:
        producto = producto_por_id(conexion, producto_id)
        if producto is None:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        conexion.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
        conexion.commit()
        return {"mensaje": "Producto eliminado", "producto": producto, "eliminado_por": admin["username"]}
    finally:
        conexion.close()
