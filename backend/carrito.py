# Lógica del carrito de compras de Tech Store (EN MEMORIA, sin persistencia).
#
# El carrito es un diccionario sencillo {id_producto: cantidad}, uno por
# sesión de usuario. Las funciones reciben el catálogo (CATALOGO_PRODUCTOS de
# frontend/catalogo.py) como parámetro: así este módulo NO importa nada de
# frontend/ y no hay dependencias circulares.
#
# Reglas de negocio implementadas aquí:
#   - El precio actual es la clave "precio" del catálogo; "precio_anterior" y
#     "descuento" son informativos y NO se vuelven a descontar.
#   - Los totales se calculan con Decimal (biblioteca estándar) para evitar
#     errores de punto flotante.
#   - Las operaciones inválidas (ID inexistente, cantidad no entera positiva)
#     se rechazan SIN modificar el carrito.
#   - No hay inventario, reservas ni pagos: solo agregar, modificar y eliminar.

from decimal import Decimal


def _buscar_producto(catalogo: list[dict], producto_id) -> dict | None:
    """Devuelve el producto del catálogo con ese ID exacto, o None.

    El ID debe ser un entero real del catálogo (no un booleano): si se pasa
    True/False o un ID que no existe, devuelve None.
    """
    if isinstance(producto_id, bool) or not isinstance(producto_id, int):
        return None
    for item in catalogo:
        if item["id"] == producto_id:
            return item
    return None


def _precio_actual(item: dict) -> Decimal:
    """Precio actual del producto como Decimal.

    Acepta el formato viejo (clave "precio", en EUR) y el nuevo de SQLite
    ("precio_crc", colones enteros). El resultado se usa para validar y
    para sumar totales SIN volver a redondear.
    """
    if "precio_crc" in item:
        return Decimal(str(item["precio_crc"]))
    return Decimal(str(item["precio"]))


def _cantidad_valida(cantidad) -> bool:
    """Una cantidad es válida solo si es un entero positivo (no un booleano)."""
    return isinstance(cantidad, int) and not isinstance(cantidad, bool) and cantidad > 0


def agregar(carrito: dict, catalogo: list[dict], producto_id, cantidad: int = 1) -> bool:
    """Agrega un producto al carrito (o suma cantidad si ya estaba).

    Devuelve True si la operación fue válida, False si fue rechazada.
    Una operación rechazada NO modifica el carrito.
    """
    if not _cantidad_valida(cantidad):
        return False
    item = _buscar_producto(catalogo, producto_id)
    if item is None:
        return False
    precio = _precio_actual(item)
    if precio < 0:
        return False
    carrito[item["id"]] = carrito.get(item["id"], 0) + cantidad
    return True


def incrementar(carrito: dict, catalogo: list[dict], producto_id) -> bool:
    """Suma 1 a la cantidad de un producto YA presente en el carrito."""
    item = _buscar_producto(catalogo, producto_id)
    if item is None or item["id"] not in carrito:
        return False
    carrito[item["id"]] += 1
    return True


def disminuir(carrito: dict, catalogo: list[dict], producto_id) -> bool:
    """Resta 1 a la cantidad de un producto del carrito.

    La cantidad NUNCA baja de 1: para quitar el artículo por completo se
    usa eliminar().
    """
    item = _buscar_producto(catalogo, producto_id)
    if item is None or item["id"] not in carrito:
        return False
    if carrito[item["id"]] > 1:
        carrito[item["id"]] -= 1
    return True


def eliminar(carrito: dict, producto_id) -> bool:
    """Quita por completo un producto del carrito.

    Si el producto no estaba en el carrito, la operación es segura y
    devuelve False sin cambiar nada.
    """
    if isinstance(producto_id, bool) or not isinstance(producto_id, int):
        return False
    if producto_id in carrito:
        del carrito[producto_id]
        return True
    return False


def contar_unidades(carrito: dict) -> int:
    """Total de UNIDADES (suma de cantidades), no de filas distintas."""
    return sum(carrito.values())


def calcular_total(carrito: dict, catalogo: list[dict]) -> Decimal:
    """Suma de subtotales (precio unitario × cantidad) con Decimal.

    Usa el precio actual del catálogo ("precio_crc" en SQLite, "precio" en
    el respaldo viejo); los descuentos ya están reflejados en ese valor y
    no se aplican por segunda vez. El resultado se redondea a 2 decimales.
    """
    total = Decimal("0")
    for pid, cantidad in carrito.items():
        item = _buscar_producto(catalogo, pid)
        if item is None:
            continue
        total += _precio_actual(item) * cantidad
    return total.quantize(Decimal("0.01"))


def resumen_lineas(carrito: dict, catalogo: list[dict]) -> list[dict]:
    """Lista de líneas del carrito para pintarla en la interfaz.

    Cada línea trae nombre, precio unitario, cantidad, subtotal y la ruta
    de imagen existente del producto (sin duplicar el catálogo).
    """
    lineas = []
    for pid, cantidad in carrito.items():
        item = _buscar_producto(catalogo, pid)
        if item is None:
            continue
        precio = _precio_actual(item)
        lineas.append({
            "id": pid,
            "nombre": item["nombre"],
            "imagen": item["imagen"],
            "precio_unitario": precio,
            "cantidad": cantidad,
            "subtotal": (precio * cantidad).quantize(Decimal("0.01")),
        })
    return lineas
