from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import crear_tablas, sembrar_datos
from routers import auth, categorias, productos


@asynccontextmanager
async def lifespan(app: FastAPI):
    crear_tablas()
    sembrar_datos()
    yield


app = FastAPI(
    title="API de la Tienda",
    description="CRUD de productos y categorías organizado con APIRouter",
    version="2.0.0",
    openapi_url="/schema",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(productos.router)
app.include_router(categorias.router)


@app.get("/", tags=["Inicio"], summary="Mostrar bienvenida")
def inicio():
    return {"mensaje": "API de la Tienda funcionando. Visita /docs"}
