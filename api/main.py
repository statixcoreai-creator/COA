# API REST de Tech Store (FastAPI + Uvicorn, SOLO desarrollo local).
#
# Capa de comunicación independiente para una futura aplicación
# administrativa: consulta y modifica productos de SQLite.
#
# Reglas:
#   - SQLite es la ÚNICA fuente de información: todo pasa por
#     database/productos_db.py (no hay SQL propio aquí).
#   - NO se importa Flet ni frontend/: esta capa es independiente.
#   - El id de cada producto NUNCA se modifica desde la API.
#   - Escucha solo en 127.0.0.1 (ver comando de arranque al final).
#
# Arranque (desde la raíz del proyecto):
#   .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8010
# (El puerto 8000 ya lo ocupa otro programa en esta máquina; el 8010 está libre.)
# Documentación interactiva (Swagger): http://127.0.0.1:8010/docs

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, field_validator

from database import productos_db

app = FastAPI(
    title="Tech Store API",
    version="0.1.0",
    description="Consulta y edición de productos de Tech Store (SQLite). "
                "Solo desarrollo local.",
)


class ProductoActualizacion(BaseModel):
    """Campos autorizados de un PATCH. Cualquier otro campo se rechaza."""

    # extra="forbid": enviar campos no listados (ej. "id") da 422.
    model_config = ConfigDict(extra="forbid")

    nombre: str | None = None
    descripcion: str | None = None
    categoria: str | None = None
    # Los precios llegan por separado: CRC (colones, entero) y USD.
    precio_crc: int | None = None
    precio_usd: float | None = None

    @field_validator("nombre", "descripcion", "categoria")
    @classmethod
    def _texto_no_vacio(cls, valor: str | None) -> str | None:
        if valor is not None and not valor.strip():
            raise ValueError("El texto no puede estar vacío")
        return valor

    @field_validator("precio_crc")
    @classmethod
    def _crc_no_negativo(cls, valor: int | None) -> int | None:
        if valor is not None and valor < 0:
            raise ValueError("precio_crc no puede ser negativo")
        return valor

    @field_validator("precio_usd")
    @classmethod
    def _usd_no_negativo(cls, valor: float | None) -> float | None:
        if valor is not None and valor < 0:
            raise ValueError("precio_usd no puede ser negativo")
        return valor


@app.get("/productos", summary="Listar todos los productos")
def listar_productos() -> list[dict]:
    """Devuelve todos los productos de la base de datos."""
    return productos_db.obtener_todos()


@app.get("/productos/{producto_id}", summary="Consultar un producto por id")
def obtener_producto(producto_id: int) -> dict:
    """Devuelve un producto. 404 si el id no existe."""
    producto = productos_db.obtener_por_id(producto_id)
    if producto is None:
        raise HTTPException(status_code=404,
                            detail=f"No existe el producto {producto_id}")
    return producto


@app.patch("/productos/{producto_id}",
           summary="Actualizar campos autorizados de un producto")
def actualizar_producto(producto_id: int,
                        cambios: ProductoActualizacion) -> dict:
    """Actualiza nombre, descripcion, categoria, precio_crc y/o precio_usd.

    El id nunca se modifica. 404 si el producto no existe; 422 si los
    datos son inválidos (campos no autorizados, precios negativos, etc.).
    """
    try:
        actualizado = productos_db.actualizar_por_id(
            producto_id, **cambios.model_dump(exclude_none=True))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    if actualizado is None:
        raise HTTPException(status_code=404,
                            detail=f"No existe el producto {producto_id}")
    return actualizado