"""Pruebas del CRUD persistido y de los permisos de la API."""

import os
from pathlib import Path

TEST_DATABASE = Path(__file__).with_name("tienda_test.db")
os.environ["DATABASE_PATH"] = str(TEST_DATABASE)
if TEST_DATABASE.exists():
    TEST_DATABASE.unlink()

from fastapi.testclient import TestClient

from main import app


def obtener_token(cliente: TestClient, username: str, password: str) -> str:
    respuesta = cliente.post("/auth/login", data={"username": username, "password": password})
    assert respuesta.status_code == 200
    return respuesta.json()["access_token"]


def encabezado(cliente: TestClient, username: str, password: str) -> dict:
    return {"Authorization": f"Bearer {obtener_token(cliente, username, password)}"}


def test_api_persistida_y_roles():
    with TestClient(app) as cliente:
        assert cliente.get("/").status_code == 200

        # La lectura es publica; escribir sin token devuelve 401.
        iniciales = cliente.get("/productos")
        assert iniciales.status_code == 200
        assert len(iniciales.json()) == 4
        assert cliente.post("/productos", json={"nombre": "Tablet", "categoria_id": 1, "precio": 900000}).status_code == 401

        token_ana = encabezado(cliente, "ana@tienda.com", "ana123")
        creada = cliente.post(
            "/categorias",
            json={"nombre": "Pruebas SQLite", "descripcion": "Categoria temporal"},
            headers=token_ana,
        )
        assert creada.status_code == 201
        categoria_id = creada.json()["categoria"]["id"]

        producto = cliente.post(
            "/productos",
            json={"nombre": "Producto persistente", "categoria_id": categoria_id, "precio": 12345, "disponible": True},
            headers=token_ana,
        )
        assert producto.status_code == 201
        producto_id = producto.json()["producto"]["id"]
        assert cliente.get(f"/productos/{producto_id}").json()["nombre"] == "Producto persistente"

        # Ana tiene token, pero no permiso de borrar: 403.
        assert cliente.delete(f"/categorias/{categoria_id}", headers=token_ana).status_code == 403

        token_admin = encabezado(cliente, "admin@tienda.com", "admin123")
        # Integridad: ni siquiera el admin borra una categoria con productos: 400.
        assert cliente.delete(f"/categorias/{categoria_id}", headers=token_admin).status_code == 400
        assert cliente.delete(f"/productos/{producto_id}", headers=token_admin).status_code == 200
        assert cliente.delete(f"/categorias/{categoria_id}", headers=token_admin).status_code == 200

        # Error 404 y consulta JOIN solicitada en el reto.
        assert cliente.get("/categorias/999999").status_code == 404
        relacionados = cliente.get("/categorias/1/productos")
        assert relacionados.status_code == 200
        assert relacionados.json()["nombre"] == "Periféricos"
        assert len(relacionados.json()["productos"]) >= 2


def test_registro_y_persistencia_entre_clientes():
    with TestClient(app) as primer_cliente:
        nombre = "Usuario SQLite"
        registro = primer_cliente.post(
            "/auth/registro",
            json={"username": "nuevo_sqlite", "nombre": nombre, "password": "secreto123"},
        )
        assert registro.status_code == 201
        token = encabezado(primer_cliente, "nuevo_sqlite", "secreto123")
        categoria = primer_cliente.post(
            "/categorias",
            json={"nombre": "Persistencia comprobada", "descripcion": "Debe sobrevivir"},
            headers=token,
        )
        assert categoria.status_code == 201
        categoria_id = categoria.json()["categoria"]["id"]

    # Se crea otro cliente: los datos siguen en el mismo archivo SQLite.
    with TestClient(app) as segundo_cliente:
        respuesta = segundo_cliente.get(f"/categorias/{categoria_id}")
        assert respuesta.status_code == 200
        assert respuesta.json()["nombre"] == "Persistencia comprobada"
