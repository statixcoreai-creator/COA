# Acceso a datos de productos de Tech Store (SQLite, biblioteca estándar).
#
# La base de datos vive en database/techstore.db y se crea automáticamente
# la primera vez que arranca la app. Los productos se migran desde el
# respaldo temporal de frontend/catalogo.py (CATALOGO_PRODUCTOS) con
# INSERT OR IGNORE: si un producto ya existe (mismo id), NO se duplica ni
# se sobrescribe al reiniciar la aplicación.
#
# Las funciones públicas devuelven SIEMPRE la misma lista de diccionarios
# que usaba frontend/catalogo.py (mismas claves y mismo formato), así la
# interfaz y el carrito no necesitan cambiar de formato.
#
# Los precios se guardan YA CONVERTIDOS a colones (entero) y dólares
# (2 decimales). Las tasas de conversión viven en frontend/home_screen.py
# (EUR_TO_CRC y EUR_TO_USD) y la interfaz usa las claves de la BD tal cual.

# Los precios del catálogo están en EUROS. La conversión a colones y
# dólares (tasas fijas de referencia) vive en frontend/home_screen.py;
# la BD guarda los precios YA CONVERTIDOS y la interfaz lee esas claves.

import sqlite3
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

# Ruta absoluta al archivo de la base de datos (no depende del directorio
# desde el que se ejecute la app).
RUTA_BD = Path(__file__).resolve().parent / "techstore.db"

# Columnas de la tabla productos: (nombre, tipo SQLite, obligatorio).
_TABLA_PRODUCTOS = """
CREATE TABLE IF NOT EXISTS productos (
    id                INTEGER PRIMARY KEY,
    nombre            TEXT    NOT NULL,
    categoria         TEXT    NOT NULL,
    descripcion       TEXT    NOT NULL,
    specs             TEXT    NOT NULL,
    precio_crc        INTEGER NOT NULL CHECK (precio_crc >= 0),
    precio_anterior_crc INTEGER CHECK (precio_anterior_crc IS NULL OR precio_anterior_crc >= 0),
    precio_usd        REAL    NOT NULL CHECK (precio_usd >= 0),
    precio_anterior_usd REAL  CHECK (precio_anterior_usd IS NULL OR precio_anterior_usd >= 0),
    descuento         INTEGER CHECK (descuento IS NULL OR (descuento BETWEEN 0 AND 100)),
    etiqueta          TEXT,
    rating            TEXT    NOT NULL,
    destacado         INTEGER NOT NULL CHECK (destacado IN (0, 1)),
    col               INTEGER NOT NULL CHECK (col IN (3, 6)),
    imagen            TEXT    NOT NULL,
    icon              TEXT    NOT NULL
)
"""

# Consultas parametrizadas (los valores llegan con "?", nunca concatenados).
_SQL_INSERTAR = """
INSERT OR IGNORE INTO productos (
    id, nombre, categoria, descripcion, specs,
    precio_crc, precio_anterior_crc, precio_usd, precio_anterior_usd,
    descuento, etiqueta, rating, destacado, col, imagen, icon
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

_SQL_TODOS = "SELECT * FROM productos ORDER BY id"
_SQL_POR_CATEGORIA = "SELECT * FROM productos WHERE categoria = ? ORDER BY id"
_SQL_POR_ID = "SELECT * FROM productos WHERE id = ?"

# UPDATE dinámico: solo se actualizan las columnas cuyo valor NO es None.
# Las columnas y sus valores se construyen aquí, nunca con texto externo.
_COLUMNAS_EDITABLES = ("nombre", "categoria", "descripcion",
                       "precio_crc", "precio_usd")


def obtener_conexion() -> sqlite3.Connection:
    """Abre la base de datos. row_factory permite leer filas por nombre."""
    conn = sqlite3.connect(RUTA_BD)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_bd() -> None:
    """Crea la tabla productos si todavía no existe (no la borra nunca)."""
    with obtener_conexion() as conn:
        conn.execute(_TABLA_PRODUCTOS)



def _a_dolares(valor, tasa: float) -> float:
    """Convierte un precio en euros a dólares con 2 decimales."""
    return float((Decimal(str(valor)) * Decimal(str(tasa)))
                 .quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _a_colones(valor, tasa: float) -> int:
    """Convierte un precio en euros a colones enteros (redondeo half-up)."""
    return int((Decimal(str(valor)) * Decimal(str(tasa)))
               .quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _nombre_icono(icon) -> str:
    """Extrae el nombre del icono de Flet (ft.Icons.LAPTOP -> "LAPTOP").

    En Flet 1.1.4 los iconos son un enum (IntEnum); el nombre está en el
    atributo "name". Así database/ NO necesita importar Flet."""
    nombre = getattr(icon, "name", None)
    if nombre is None:
        nombre = str(icon)
    return nombre.split(".")[-1]


def migrar_catalogo(productos: list[dict], tasa_crc: float, tasa_usd: float) -> int:
    """Vuelca el catálogo de respaldo a la base de datos, sin duplicar.

    Recibe la lista de diccionarios de frontend/catalogo.py y las tasas de
    conversión EUR->CRC y EUR->USD. Usa INSERT OR IGNORE: si el id ya está,
    la fila no se toca. Devuelve cuántos productos se insertaron.
    """
    insertados = 0
    with obtener_conexion() as conn:
        conn.execute(_TABLA_PRODUCTOS)
        for p in productos:
            anterior = p.get("precio_anterior")
            cursor = conn.execute(_SQL_INSERTAR, (
                p["id"], p["nombre"], p["categoria"], p["descripcion"],
                p["specs"],
                _a_colones(p["precio"], tasa_crc),
                _a_colones(anterior, tasa_crc) if anterior is not None else None,
                _a_dolares(p["precio"], tasa_usd),
                _a_dolares(anterior, tasa_usd) if anterior is not None else None,
                p.get("descuento"), p.get("etiqueta"), p["rating"],
                1 if p.get("destacado") else 0, p["col"], p["imagen"],
                # El icono se guarda como NOMBRE (ej. "LAPTOP"); la interfaz
                # lo reconvierte a ft.Icons al leer. database/ no importa Flet.
                _nombre_icono(p["icon"]),
            ))
            insertados += cursor.rowcount if cursor.rowcount > 0 else 0
    return insertados


def _fila_a_producto(fila: sqlite3.Row) -> dict:
    """Convierte una fila de la BD al mismo diccionario que usaba el catálogo."""
    return {
        "id": fila["id"],
        "nombre": fila["nombre"],
        "categoria": fila["categoria"],
        "descripcion": fila["descripcion"],
        "specs": fila["specs"],
        "precio_crc": fila["precio_crc"],
        "precio_anterior_crc": fila["precio_anterior_crc"],
        "precio_usd": fila["precio_usd"],
        "precio_anterior_usd": fila["precio_anterior_usd"],
        "descuento": fila["descuento"],
        "etiqueta": fila["etiqueta"],
        "rating": fila["rating"],
        "destacado": bool(fila["destacado"]),
        "col": fila["col"],
        "imagen": fila["imagen"],
        # Nombre del icono como texto (ej. "LAPTOP"); la interfaz lo convierte.
        "icon": fila["icon"],
    }


def obtener_todos() -> list[dict]:
    """Todos los productos, en el mismo formato que CATALOGO_PRODUCTOS."""
    with obtener_conexion() as conn:
        return [_fila_a_producto(f) for f in conn.execute(_SQL_TODOS)]


def obtener_por_categoria(categoria: str) -> list[dict]:
    """Productos de una categoría exacta (consulta parametrizada)."""
    with obtener_conexion() as conn:
        return [_fila_a_producto(f) for f in conn.execute(_SQL_POR_CATEGORIA, (categoria,))]


def obtener_por_id(producto_id: int) -> dict | None:
    """Un producto por su id exacto, o None si no existe."""
    with obtener_conexion() as conn:
        fila = conn.execute(_SQL_POR_ID, (producto_id,)).fetchone()
    return _fila_a_producto(fila) if fila else None


def actualizar_por_id(producto_id: int, **cambios) -> dict | None:
    """Actualiza SOLO las columnas permitidas de un producto.

    Recibe por nombre las columnas editables (nombre, categoria,
    descripcion, precio_crc, precio_usd); las que lleguen como None NO se
    tocan. El id NUNCA se modifica aquí. Devuelve el producto actualizado
    o None si el id no existe.

    Validación: precios >= 0 y textos no vacíos. Si algún valor es
    inválido se lanza ValueError ANTES de tocar la base de datos.
    """
    for col in cambios:
        if col not in _COLUMNAS_EDITABLES:
            raise ValueError(f"Columna no editable: {col}")

    datos = {c: v for c, v in cambios.items() if v is not None}
    if not datos:
        raise ValueError("No se recibió ningún campo para actualizar")

    for col in ("nombre", "categoria", "descripcion"):
        if col in datos and not str(datos[col]).strip():
            raise ValueError(f"{col} no puede estar vacío")
    for col in ("precio_crc", "precio_usd"):
        if col in datos and datos[col] < 0:
            raise ValueError(f"{col} no puede ser negativo")

    asignaciones = ", ".join(f"{c} = ?" for c in datos)
    sql = f"UPDATE productos SET {asignaciones} WHERE id = ?"
    with obtener_conexion() as conn:
        cursor = conn.execute(sql, (*datos.values(), producto_id))
        if cursor.rowcount == 0:
            return None
    return obtener_por_id(producto_id)