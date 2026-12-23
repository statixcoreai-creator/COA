# Pantalla principal de Tech Store (SOLO VISUAL, sin lógica todavía).
#
# Aquí vive TODA la interfaz: se construye con funciones privadas por secciones
# (_promo_bar, _header, _hero, ...) y una única función pública,
# build_home_screen(page), que es la única que usa main.py.
#
# La app tiene DOS temas (claro y oscuro). El estado guardado en `state` dice
# cuál está activo. `render()` limpia la pantalla y la vuelve a montar entera
# con los colores del tema elegido, así que cambiar de tema es solo:
#   1) cambiar state["mode"]  y  2) llamar a render() otra vez.
# Los colores y las fuentes NO se escriben aquí: se leen de frontend/theme.py.
# Los productos viven en SQLite (database/techstore.db, módulo
# database/productos_db.py); frontend/catalogo.py es solo el respaldo que se
# migra la primera vez. El resto de textos son ficticios: no hay búsqueda,
# login ni FastAPI.

import flet as ft

from backend import carrito
from database import productos_db
from frontend import theme as th
from frontend.catalogo import CATALOGO_PRODUCTOS


# ---------------------------------------------------------------------------
# Textos y datos ficticios de MUESTRA. Puedes cambiarlos aquí a mano.
# ---------------------------------------------------------------------------

# Barra superior de avisos (se conserva el texto del proyecto anterior).
PROMO_TEXT = ("🎉 Ofertas de tecnología · Envío gratis en pedidos superiores "
              "a {shipping_threshold} · Devoluciones en 30 días")

# Enlaces que se convierten en las píldoras de filtrado por categoría.
NAV_LINKS = ["Portátiles", "Monitores", "Smartphones", "Wearables", "Audio",
             "Gaming", "Teclados", "Almacenamiento", "Redes", "Accesorios"]

# Las 4 tarjetas "Bento" de métricas: (valor, etiqueta, línea secundaria).
STATS = [
    ("10K+", "USUARIOS", "Clientes activos"),
    ("4.8★", "RATING", "Reseñas verificadas"),
    ("36M", "GARANTÍA", "3 años de cobertura"),
    ("24H", "ENVÍO", "Express asegurado"),
]


# Franja de garantías / ventajas: (título, descripción, icono).
BENEFITS = [
    ("Envío gratis", "En pedidos superiores a {shipping_threshold}",
     ft.Icons.LOCAL_SHIPPING),
    ("Devoluciones fáciles", "Tienes 30 días para cambiar de opinión", ft.Icons.REDEEM),
    ("Pago cifrado", "Protección completa en cada transacción", ft.Icons.LOCK),
    ("Soporte 24/7", "Estamos aquí para ayudarte siempre", ft.Icons.SUPPORT_AGENT),
]

# Columnas del pie de página: (título, [enlaces]).
FOOTER_COLS = [
    ("Tienda", ["Portátiles", "Smartphones", "Audio", "Gaming", "Ofertas"]),
    ("Soporte", ["Centro de ayuda", "Envíos", "Devoluciones", "Garantía", "Contacto"]),
    ("Compañía", ["Sobre nosotros", "Trabaja con nosotros", "Prensa", "Sostenibilidad"]),
    ("Legal", ["Privacidad", "Términos", "Cookies", "Aviso legal"]),
]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def _full_width(content: ft.Control) -> ft.Container:
    """Envuelve una sección para que aproveche el ancho disponible.

    Con `th.MAX_WIDTH = None` no se pone ningún ancho: el `Column` raíz de la
    página usa `STRETCH` y obliga a este contenedor a llegar de borde a borde.
    Con `th.MAX_WIDTH` numérico, se limita y se centra.
    """
    if th.MAX_WIDTH is None:
        return ft.Container(content=content)
    return ft.Container(max_width=th.MAX_WIDTH, alignment=ft.Alignment.CENTER,
                        content=content)


def _section(content: ft.Control, top: int = 24, bottom: int = 24) -> ft.Container:
    """Sección a ancho completo con margen lateral."""
    return ft.Container(
        padding=ft.Padding(th.CONTENT_PADDING, top, th.CONTENT_PADDING, bottom),
        content=_full_width(content),
    )


def _category_counts() -> dict[str, int]:
    """Cuántos productos hay por categoría (para el contador de las píldoras)."""
    counts = {link: 0 for link in NAV_LINKS}
    for p in productos_db.obtener_todos():
        counts[p["categoria"]] = counts.get(p["categoria"], 0) + 1
    return counts


# ---------------------------------------------------------------------------
# Piezas sueltas (solo maquetan; no toman decisiones de negocio)
# ---------------------------------------------------------------------------

def _pill(t: dict[str, str], label: str, count: int | None,
          selected: bool, on_click) -> ft.Container:
    """Píldora de categoría con contador monoespaciado entre corchetes."""
    return ft.Container(
        bgcolor=t["accent_bg"] if selected else t["bg_surface"],
        border=ft.Border.all(1, t["accent_bg"] if selected else t["border"]),
        border_radius=20,
        padding=ft.Padding(14, 8, 14, 8),
        ink=True,
        on_click=on_click,
        content=ft.Row(
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(label, size=13,
                        weight=ft.FontWeight.W_600 if selected else ft.FontWeight.W_500,
                        font_family=th.FONT_UI_SEMI if selected else th.FONT_UI,
                        color=t["accent_fg"] if selected else t["text_primary"]),
                ft.Text(f"[{count}]" if count is not None else "", size=10,
                        font_family=th.FONT_MONO,
                        color=t["accent_fg"] if selected else t["text_secondary"],
                        visible=count is not None),
            ],
        ),
    )


def _stat_card(t: dict[str, str], value: str, label: str, sub: str) -> ft.Container:
    """Tarjeta de métrica (10K+, 4.8★, ...) dentro de la fila Bento."""
    return ft.Container(
        col={"xs": 6, "md": 3},
        bgcolor=t["bg_surface"],
        border=ft.Border.all(1, t["border"]),
        border_radius=12,
        padding=16,
        content=ft.Column(
            spacing=4,
            controls=[
                ft.Text(value, size=22, weight=ft.FontWeight.BOLD,
                        font_family=th.FONT_MONO_BOLD, color=t["text_primary"]),
                ft.Text(label, size=12, weight=ft.FontWeight.W_600,
                        font_family=th.FONT_UI_MED, color=t["text_primary"]),
                ft.Text(sub, size=11, font_family=th.FONT_UI, color=t["text_secondary"]),
            ],
        ),
    )


# ---------------------------------------------------------------------------
# Utilidades de formato de precios (los datos vienen ya convertidos de SQLite)
# ---------------------------------------------------------------------------

# Tasas fijas de referencia, consultadas el 23/12/2026 UTC (no son en vivo).
# Se usan SOLO al migrar el catálogo a SQLite (database/productos_db.py).
EUR_TO_USD = 1.070243
EUR_TO_CRC = 473.341667
# Umbral de envío gratis: en colones y dólares ya convertidos (50 € ≈ 23.667 ₡
# y 53,51 $). Es texto decorativo; cámbialo a mano si lo necesitas.
SHIPPING_THRESHOLD_CRC = 23667
SHIPPING_THRESHOLD_USD = 53.51


def _icono(nombre: str) -> str:
    """Convierte el nombre de icono guardado en SQLite ("LAPTOP") en el
    icono de Flet correspondiente (ft.Icons.LAPTOP). Si no existe, usa un
    icono genérico de etiqueta para no romper la tarjeta."""
    return getattr(ft.Icons, nombre, ft.Icons.LABEL)


def _precio_crc(precio) -> str:
    """Formatea un precio ya convertido a colones (entero), al colón."""
    if precio is None:
        return ""
    return f"₡{int(precio):,}".replace(",", ".")


def _precio_usd(precio) -> str:
    """Formatea un precio ya convertido a dólares (2 decimales)."""
    if precio is None:
        return ""
    return f"${float(precio):,.2f}"


def _precio_str(precio) -> str:
    """Devuelve el precio ya convertido a colones y dólares."""
    if precio is None:
        return ""
    return f"{_precio_crc(precio)} · {_precio_usd(precio)}"


def _insignia(item: dict) -> str:
    """Texto de la insignia de la tarjeta.

    Regla: si el producto tiene descuento, se muestra "-X%"; si no tiene
    descuento pero sí etiqueta (ej. "Nuevo"), se muestra la etiqueta; si no
    tiene ninguna de las dos, la insignia queda oculta.
    """
    if item["descuento"] is not None:
        return f"-{item['descuento']}%"
    return item["etiqueta"] or ""


def _product_card(t: dict[str, str], item: dict, add_to_cart) -> ft.Container:
    """Tarjeta de producto: título+specs, insignia, imagen (o icono de
    respaldo), valoración, precio y botón `+` que agrega al carrito."""
    return ft.Container(
        col={"xs": 12, "sm": 6, "md": item["col"]},
        bgcolor=t["bg_surface"],
        border=ft.Border.all(1, t["border"]),
        border_radius=14,
        padding=16,
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    controls=[
                        ft.Column(
                            spacing=2,
                            expand=True,
                            controls=[
                                ft.Text(item["nombre"], size=15,
                                        weight=ft.FontWeight.W_600,
                                        font_family=th.FONT_UI_SEMI,
                                        color=t["text_primary"],
                                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(item["specs"], size=11, font_family=th.FONT_MONO,
                                        color=t["text_secondary"],
                                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(item["descripcion"], size=11, font_family=th.FONT_UI,
                                        color=t["text_secondary"],
                                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                            ],
                        ),
                        ft.Container(
                            visible=bool(_insignia(item)),
                            bgcolor=t["accent_bg"],
                            padding=ft.Padding(8, 3, 8, 3),
                            border_radius=6,
                            content=ft.Text(_insignia(item), size=10,
                                            weight=ft.FontWeight.BOLD,
                                            font_family=th.FONT_MONO_BOLD,
                                            color=t["accent_fg"]),
                        ),
                    ],
                ),
                ft.Container(
                    height=th.CARD_THUMB_HEIGHT,
                    bgcolor=t["bg_subtle"],
                    border=ft.Border.all(1, t["border"]),
                    border_radius=12,
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    # Imagen del producto (clave "imagen" del catalogo). La foto
                    # llena el recuadro (COVER) y se recorta lo que sobre.
                    # El icono de respaldo ("icon") se muestra si la imagen falla.
                    content=ft.Image(
                        src=item["imagen"], expand=True,
                        fit=ft.BoxFit.COVER, border_radius=12,
                        error_content=ft.Icon(_icono(item["icon"]), size=56,
                                              color=t["text_secondary"]),
                    ),
                ),
                ft.Row(
                    spacing=4,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(ft.Icons.STAR, size=13, color=t["alert"]),
                        ft.Text(item["rating"], size=11, font_family=th.FONT_MONO,
                                color=t["text_secondary"]),
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Column(
                            expand=True,
                            spacing=1,
                            controls=[
                                ft.Text(_precio_crc(item["precio_crc"]), size=14,
                                        weight=ft.FontWeight.BOLD,
                                        font_family=th.FONT_MONO_BOLD,
                                        color=t["text_primary"]),
                                ft.Text(_precio_usd(item["precio_usd"]), size=12,
                                        font_family=th.FONT_MONO,
                                        color=t["text_primary"]),
                                ft.Text(_precio_str(item["precio_anterior_crc"]), size=9,
                                        font_family=th.FONT_MONO,
                                        color=t["text_secondary"],
                                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS,
                                        visible=item["precio_anterior_crc"] is not None,
                                        style=ft.TextStyle(
                                            decoration=ft.TextDecoration.LINE_THROUGH)),
                            ],
                        ),
                        # Acción explícita: mantiene la lógica del carrito y
                        # ayuda a entender qué hace el control.
                        ft.Container(
                            height=36, border_radius=10,
                            bgcolor=t["accent_bg"],
                            alignment=ft.Alignment.CENTER,
                            ink=True,
                            on_click=lambda e, pid=item["id"]: add_to_cart(pid),
                            padding=ft.Padding(10, 0, 10, 0),
                            content=ft.Row(
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(ft.Icons.ADD, size=16, color=t["accent_fg"]),
                                    ft.Text("Añadir", size=12, weight=ft.FontWeight.W_600,
                                            font_family=th.FONT_UI_SEMI,
                                            color=t["accent_fg"], no_wrap=True),
                                ],
                            ),
                        ),
                    ],
                ),
            ],
        ),
    )


def _catalogue_tile(t: dict[str, str], show_all) -> ft.Container:
    """Casilla Bento de cierre: lleva al catálogo completo (limpia el filtro)."""
    return ft.Container(
        col={"xs": 12, "sm": 6, "md": 6},
        bgcolor=t["bg_subtle"],
        border=ft.Border.all(1, t["border"]),
        border_radius=14,
        padding=16,
        alignment=ft.Alignment.CENTER,
        ink=True,
        on_click=show_all,
        content=ft.Row(
            spacing=10,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text("Ver todo el catálogo", size=15, weight=ft.FontWeight.W_600,
                        font_family=th.FONT_UI_SEMI, color=t["text_primary"]),
                ft.Icon(ft.Icons.ARROW_FORWARD, size=18, color=t["alert"]),
            ],
        ),
    )


def _benefit_item(t: dict[str, str], title: str, desc: str, icon: str) -> ft.Container:
    return ft.Container(
        col={"xs": 12, "sm": 6, "md": 3},
        content=ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(icon, size=26, color=t["alert"]),
                ft.Column(
                    spacing=2,
                    expand=True,
                    controls=[
                        ft.Text(title, size=13, weight=ft.FontWeight.W_600,
                                font_family=th.FONT_UI_SEMI, color=t["text_primary"]),
                        ft.Text(desc, size=11, font_family=th.FONT_UI,
                                color=t["text_secondary"]),
                    ],
                ),
            ],
        ),
    )


def _hero_tile(t: dict[str, str], icon: str, w: int, h: int,
               border_color: str | None = None,
               image_src: str | None = None) -> ft.Container:
    """Casilla visual del hero con imagen de producto e icono de respaldo."""
    return ft.Container(
        width=w, height=h,
        bgcolor=t["bg_subtle"],
        border=ft.Border.all(1, border_color or t["border"]),
        border_radius=12,
        alignment=ft.Alignment.CENTER,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        content=(
            ft.Image(
                src=image_src,
                fit=ft.BoxFit.COVER,
                border_radius=12,
                error_content=ft.Icon(icon, size=32, color=t["text_secondary"]),
            )
            if image_src
            else ft.Icon(icon, size=32, color=t["text_secondary"])
        ),
    )


# ---------------------------------------------------------------------------
# Secciones de la pantalla
# ---------------------------------------------------------------------------

def _promo_bar(t: dict[str, str]) -> ft.Container:
    """Barra finísima de avisos: fondo sutil, texto monoespaciado."""
    return ft.Container(
        bgcolor=t["bg_subtle"],
        border=ft.Border(bottom=ft.BorderSide(1, t["border"])),
        padding=ft.Padding(16, 7, 16, 7),
        alignment=ft.Alignment.CENTER,
        content=ft.Text(
            PROMO_TEXT.format(shipping_threshold=(
                f"{_precio_crc(SHIPPING_THRESHOLD_CRC)} · "
                f"{_precio_usd(SHIPPING_THRESHOLD_USD)}")),
            size=11, font_family=th.FONT_MONO,
            color=t["text_secondary"], text_align=ft.TextAlign.CENTER),
    )

def _header(t: dict[str, str], state: dict, toggle_theme, badge_label: str, show_cart, on_search, on_account, on_favorites) -> ft.Container:
    """Header UNIFICADO: logo + buscador + píldora de ofertas + iconos + tema."""
    # En móvil (xs) cada bloque va en fila completa: la fila de iconos es más
    # ancha que media rejilla y, si se deja en 6/12, desborda el margen derecho.
    logo = ft.Row(
        col={"xs": 12, "sm": 6, "lg": 3},
        spacing=8,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            # Logotipo: hoy es un icono. Para poner una imagen real del logo,
            # sustituir este ft.Icon por ft.Image(src="images/logo.svg",
            # width=24, height=24) guardando el archivo en assets/images/.
            ft.Icon(ft.Icons.MEMORY, size=24, color=t["text_primary"]),
            ft.Text("Tech Store", size=18, weight=ft.FontWeight.W_800,
                    font_family=th.FONT_UI_BLACK, color=t["text_primary"], no_wrap=True),
        ],
    )

    search = ft.TextField(
        col={"xs": 12, "sm": 6, "lg": 4},
        hint_text="¿Qué estás buscando?",
        prefix_icon=ft.Icons.SEARCH,
        filled=True,
        fill_color=t["bg_subtle"],
        border=ft.NoInputBorder(),
        border_radius=10,
        dense=True,
        height=40,
        color=t["text_primary"],
        hint_style=ft.TextStyle(color=t["text_secondary"], font_family=th.FONT_UI),
        content_padding=ft.Padding(12, 8, 12, 8),
        on_change=lambda e: on_search(e.control.value),
    )

    # Píldora OUTLINE (borde fino + punto ámbar) en lugar del botón amarillo.
    offers_pill = ft.Container(
        border=ft.Border.all(1, t["alert"]),
        border_radius=20,
        padding=ft.Padding(10, 5, 10, 5),
        content=ft.Row(
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(width=7, height=7, border_radius=4, bgcolor=t["alert"]),
                ft.Text("OFERTAS FLASH", size=10, weight=ft.FontWeight.BOLD,
                        font_family=th.FONT_MONO_BOLD, color=t["alert"], no_wrap=True),
            ],
        ),
    )

    icons = ft.Row(
        col={"xs": 12, "sm": 6, "lg": 5},
        spacing=2,
        alignment=ft.MainAxisAlignment.END,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        wrap=True,
        run_spacing=4,
        controls=[
            offers_pill,
            ft.IconButton(
                icon=(ft.Icons.LIGHT_MODE_OUTLINED if state["mode"] == "dark"
                      else ft.Icons.DARK_MODE_OUTLINED),
                icon_color=t["text_primary"],
                hover_color=t["bg_subtle"],
                tooltip="Cambiar tema claro/oscuro",
                on_click=toggle_theme,
            ),
            ft.IconButton(ft.Icons.PERSON_OUTLINED, icon_color=t["text_primary"],
                          hover_color=t["bg_subtle"], tooltip="Mi cuenta",
                          on_click=on_account),
            ft.IconButton(ft.Icons.FAVORITE_BORDER, icon_color=t["text_primary"],
                          hover_color=t["bg_subtle"], tooltip="Favoritos",
                          on_click=on_favorites),
            ft.Container(
                badge=ft.Badge(label=badge_label, bgcolor=t["accent_bg"],
                               text_color=t["accent_fg"], small_size=14, large_size=14,
                               padding=ft.Padding(4, 0, 4, 0)),
                content=ft.IconButton(ft.Icons.SHOPPING_BAG_OUTLINED,
                                      icon_color=t["text_primary"],
                                      hover_color=t["bg_subtle"], tooltip="Carrito",
                                      on_click=show_cart),
            ),
        ],
    )

    return ft.Container(
        bgcolor=t["bg_surface"],
        border=ft.Border(bottom=ft.BorderSide(1, t["border"])),
        content=_full_width(
            ft.Container(
                padding=ft.Padding(th.CONTENT_PADDING, 12, th.CONTENT_PADDING, 12),
                content=ft.ResponsiveRow(spacing=14, run_spacing=10,
                                         vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                         controls=[logo, search, icons]),
            )
        ),
    )


def _featured_carousel(t: dict[str, str], add_to_cart) -> ft.Container:
    """Carrusel horizontal con los 5 productos destacados (destacado=True)."""
    # Filtramos los productos destacados del catálogo (ahora desde SQLite)
    featured = [p for p in productos_db.obtener_todos() if p.get("destacado")]
    
    def make_card(item: dict) -> ft.Container:
        """Tarjeta compacta para el carrusel (más ancha que alta)."""
        return ft.Container(
            width=280,  # Ancho fijo: todas las tarjetas miden igual y no se estiran
            bgcolor=t["bg_surface"],
            border=ft.Border.all(1, t["border"]),
            border_radius=14,
            padding=16,
            content=ft.Column(
                spacing=10,
                controls=[
                    # Imagen del producto (llena el ancho, alto fijo 140px)
                    ft.Container(
                        height=140,
                        bgcolor=t["bg_subtle"],
                        border=ft.Border.all(1, t["border"]),
                        border_radius=10,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                        content=ft.Image(
                            src=item["imagen"], expand=True,
                            fit=ft.BoxFit.COVER, border_radius=10,
                            error_content=ft.Icon(_icono(item["icon"]), size=48,
                                                  color=t["text_secondary"]),
                        ),
                    ),
                    # Nombre y specs
                    ft.Column(spacing=2, controls=[
                        ft.Text(item["nombre"], size=14, weight=ft.FontWeight.W_600,
                                font_family=th.FONT_UI_SEMI,
                                color=t["text_primary"], max_lines=2,
                                overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(item["specs"], size=10, font_family=th.FONT_MONO,
                                color=t["text_secondary"], max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS),
                    ]),
                    # Precio y botón
                    ft.Row(
                        spacing=8,
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                expand=True,
                                spacing=1,
                                controls=[
                                    ft.Text(_precio_str(item["precio_crc"]), size=12,
                                            weight=ft.FontWeight.BOLD,
                                            font_family=th.FONT_MONO_BOLD,
                                            color=t["text_primary"]),
                                    ft.Text(_precio_str(item["precio_anterior_crc"]), size=9,
                                            font_family=th.FONT_MONO,
                                            color=t["text_secondary"],
                                            visible=item["precio_anterior_crc"] is not None,
                                            style=ft.TextStyle(
                                                decoration=ft.TextDecoration.LINE_THROUGH)),
                                ],
                            ),
                            # Mismo ID = mismo artículo del carrito: el botón
                            # usa el mismo handler _add_to_cart que las tarjetas
                            # del catálogo completo (cantidad acumulada).
                            ft.Container(
                                width=36, height=36,
                                bgcolor=t["accent_bg"],
                                border_radius=10,
                                alignment=ft.Alignment.CENTER,
                                ink=True,
                                on_click=lambda e, pid=item["id"]: add_to_cart(pid),
                                content=ft.Icon(ft.Icons.ADD, size=18,
                                                color=t["accent_fg"]),
                            ),
                        ],
                    ),
                ],
            ),
        )
    
    # Creamos las tarjetas para cada producto destacado
    cards = [make_card(p) for p in featured]

    # Row con scroll horizontal: cada tarjeta es un elemento, no una "página".
    # En Flet 1.1.4 el parámetro de scroll de Row se llama `scroll`
    # (acepta ft.ScrollMode.ALWAYS), no `scroll_mode`.
    # Posición de scroll del carrusel: empieza en 0 porque row.offset
    # es None hasta que el usuario scrollea por primera vez.
    scroll_pos = {"x": 0}
    carousel_index = {"value": 0}

    # ListView horizontal: respeta el ancho del contenedor padre y
    # las tarjetas se cortan en el borde en lugar de desbordarse.
    row = ft.ListView(
        controls=cards,
        horizontal=True,       # scroll horizontal
        height=320,            # altura de la zona del carrusel
        spacing=12,            # separación entre tarjetas
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
    )

    position_text = ft.Text(
        f"1 / {len(cards)}",
        size=11,
        font_family=th.FONT_MONO,
        color=t["text_secondary"],
    )
    dots = [
        ft.Container(
            width=18 if i == 0 else 7,
            height=7,
            border_radius=4,
            bgcolor=t["alert"] if i == 0 else t["border"],
        )
        for i in range(len(cards))
    ]

    def update_indicator() -> None:
        position_text.value = f"{carousel_index['value'] + 1} / {len(cards)}"
        position_text.update()
        for i, dot in enumerate(dots):
            dot.width = 18 if i == carousel_index["value"] else 7
            dot.bgcolor = t["alert"] if i == carousel_index["value"] else t["border"]
            dot.update()

    # scroll_to es una coroutine en Flet 1.1.4: sin await nunca se ejecuta.
    async def prev_clicked(e):
        carousel_index["value"] = max(0, carousel_index["value"] - 1)
        scroll_pos["x"] = carousel_index["value"] * 292
        await row.scroll_to(offset=scroll_pos["x"], duration=300)
        update_indicator()

    async def next_clicked(e):
        carousel_index["value"] = min(len(cards) - 1, carousel_index["value"] + 1)
        scroll_pos["x"] = carousel_index["value"] * 292
        await row.scroll_to(offset=scroll_pos["x"], duration=300)
        update_indicator()

    return _section(
        ft.Column(spacing=16, controls=[
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(spacing=2, controls=[
                        ft.Text("Productos destacados", size=22, weight=ft.FontWeight.W_800,
                                font_family=th.FONT_UI_BLACK, color=t["text_primary"]),
                        ft.Text("Lo mejor de nuestra colección", size=12, font_family=th.FONT_UI,
                                color=t["text_secondary"]),
                    ]),
                    ft.Row(
                        spacing=8,
                        wrap=True,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            position_text,
                            ft.Row(spacing=4, controls=dots),
                            ft.IconButton(ft.Icons.CHEVRON_LEFT, icon_color=t["text_secondary"],
                                          tooltip="Anterior", on_click=prev_clicked),
                            ft.IconButton(ft.Icons.CHEVRON_RIGHT, icon_color=t["text_secondary"],
                                          tooltip="Siguiente", on_click=next_clicked),
                        ],
                    ),
                ],
            ),
            row,
        ]),
        top=0, bottom=24,
    )


def _hero(t: dict[str, str], on_explore, on_offers) -> ft.Container:
    """Banner principal con composición visual de productos destacados."""
    left = ft.Column(
        col={"xs": 12, "md": 6},
        spacing=14,
        controls=[
            ft.Container(
                border=ft.Border.all(1, t["alert"]),
                border_radius=20,
                padding=ft.Padding(12, 5, 12, 5),
                content=ft.Text("NUEVA COLECCIÓN · HASTA -40%", size=10,
                                weight=ft.FontWeight.BOLD, font_family=th.FONT_MONO_BOLD,
                                color=t["alert"], no_wrap=True),
            ),
            ft.Text("La tecnología que te acompaña cada día", size=34,
                    weight=ft.FontWeight.W_800, font_family=th.FONT_UI_BLACK,
                    color=t["text_primary"]),
            ft.Text("Hardware de precisión con garantía oficial, envío gratis y "
                    "devoluciones en 30 días.", size=14, font_family=th.FONT_UI,
                    color=t["text_secondary"]),
            ft.Row(
                spacing=12, wrap=True, run_spacing=10,
                controls=[
                    ft.Button(
                        content=ft.Text("Explorar catálogo", no_wrap=True,
                                        weight=ft.FontWeight.W_600,
                                        font_family=th.FONT_UI_SEMI),
                        height=44,
                        style=ft.ButtonStyle(
                            bgcolor=t["accent_bg"], color=t["accent_fg"],
                            shape=ft.RoundedRectangleBorder(radius=10),
                            padding=ft.Padding.symmetric(horizontal=22, vertical=0)),
                        on_click=on_explore),
                    ft.OutlinedButton(
                        content=ft.Text("Ofertas de la semana", no_wrap=True,
                                        weight=ft.FontWeight.W_600,
                                        font_family=th.FONT_UI_SEMI),
                        height=44,
                        style=ft.ButtonStyle(
                            side=ft.BorderSide(1, t["border"]), color=t["text_primary"],
                            shape=ft.RoundedRectangleBorder(radius=10),
                            padding=ft.Padding.symmetric(horizontal=20, vertical=0)),
                        on_click=on_offers),
                ],
            ),
            ft.Text("ENVÍO 24 H · GARANTÍA 3 AÑOS · DEVOLUCIÓN 30 DÍAS", size=11,
                    font_family=th.FONT_MONO, color=t["text_secondary"]),
        ],
    )

    # Casillas decorativas (adorno puro, sin función real).
    right = ft.Row(
        col={"xs": 12, "md": 6},
        alignment=ft.MainAxisAlignment.CENTER,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=14,
        controls=[
            ft.Column(spacing=14, controls=[
                _hero_tile(t, ft.Icons.LAPTOP_MAC, 170, 120,
                           image_src="images/productos/laptop-zenith.png"),
                _hero_tile(t, ft.Icons.KEYBOARD, 170, 90,
                           image_src="images/productos/teclado-k8.png"),
            ]),
            ft.Column(spacing=14, controls=[
                _hero_tile(t, ft.Icons.SMARTPHONE, 130, 150,
                           image_src="images/productos/smartphone-nova.png"),
                _hero_tile(t, ft.Icons.HEADPHONES, 130, 100, t["alert"],
                           image_src="images/productos/auriculares-anc.png"),
            ]),
        ],
    )

    return _section(
        ft.Container(
            min_height=360,
            bgcolor=t["bg_surface"],
            gradient=ft.LinearGradient(
                colors=[t["bg_surface"], t["bg_subtle"]],
                begin=ft.Alignment.TOP_LEFT, end=ft.Alignment.BOTTOM_RIGHT),
            border=ft.Border.all(1, t["border"]),
            border_radius=16,
            padding=ft.Padding(32, 30, 32, 30),
            content=ft.ResponsiveRow(spacing=40, run_spacing=24,
                                     vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                     controls=[left, right]),
        ),
        top=28, bottom=24,
    )


def _stats(t: dict[str, str]) -> ft.Container:
    """Las métricas FUERA del banner, en 4 tarjetas Bento independientes."""
    return _section(
        ft.ResponsiveRow(
            columns=12, spacing=12, run_spacing=12,
            controls=[_stat_card(t, v, l, s) for v, l, s in STATS]),
        top=0, bottom=24,
    )


def _categories(t: dict[str, str], state: dict, select_cat) -> ft.Container:
    """Filtros: píldoras de categoría con contador y toggle (clic activa/desactiva)."""
    counts = _category_counts()
    pills = [
        _pill(t, "Todas", len(productos_db.obtener_todos()), state["cat"] == 0,
              select_cat(0))
    ]
    for i, link in enumerate(NAV_LINKS, start=1):
        pills.append(_pill(t, link, counts.get(link, 0), state["cat"] == i,
                           select_cat(i)))
    return _section(
        ft.Row(spacing=10, wrap=True, run_spacing=10,
               vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=pills),
        top=0, bottom=24,
    )


def _products(t: dict[str, str], add_to_cart, cat: int = 0, show_all=None, search: str = "", offers: bool = False, on_show_all=None) -> ft.Container:
    """Encabezado de sección + rejilla Bento de productos (6+3+3 y luego 3).

    Si cat > 0, la rejilla muestra solo los productos de esa categoría
    (cat es el índice 1..10 de NAV_LINKS; cat=0 muestra todos).
    Si search tiene texto, filtra por nombre o specs (sin distinción de mayúsculas)."""
    header = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        wrap=True, run_spacing=8,
        controls=[
            ft.Column(spacing=2, controls=[
                ft.Text("Lo más vendido de esta semana", size=13, font_family=th.FONT_UI,
                        color=t["text_secondary"])]),
            ft.Container(
                content=ft.Row(
                    spacing=4,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text("Ver todo", size=13, weight=ft.FontWeight.W_600,
                                font_family=th.FONT_UI_SEMI, color=t["alert"]),
                        ft.Icon(ft.Icons.CHEVRON_RIGHT, size=16, color=t["alert"]),
                    ],
                    wrap=True,
                ),
                on_click=on_show_all,
                ink=True,
            ),
        ],
    )
    if cat > 0:
        categoria = NAV_LINKS[cat - 1]
        visibles = productos_db.obtener_por_categoria(categoria)
    else:
        visibles = productos_db.obtener_todos()
    if search:
        term = search.lower()
        visibles = [
            p
            for p in visibles
            if term in p["nombre"].lower() or term in p["specs"].lower()
        ]
    if offers:
        visibles = [p for p in productos_db.obtener_todos()
                    if p.get("precio_anterior_crc") is not None]
    grid = ft.ResponsiveRow(
        columns=12, spacing=14, run_spacing=14,
        controls=[_product_card(t, p, add_to_cart) for p in visibles] + [_catalogue_tile(t, on_show_all)])
    return _section(ft.Column(spacing=20, controls=[header, grid]),
                    top=0, bottom=24)


def _benefits(t: dict[str, str]) -> ft.Container:
    """Franja de garantías en una sola superficie con bordes finos."""
    shipping_threshold = (f"{_precio_crc(SHIPPING_THRESHOLD_CRC)} · "
                          f"{_precio_usd(SHIPPING_THRESHOLD_USD)}")
    return _section(
        ft.Container(
            bgcolor=t["bg_surface"],
            border=ft.Border.all(1, t["border"]),
            border_radius=14,
            padding=ft.Padding(24, 18, 24, 18),
            content=ft.ResponsiveRow(
                columns=12, spacing=20, run_spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[_benefit_item(
                    t, title, desc.format(shipping_threshold=shipping_threshold), icon)
                          for title, desc, icon in BENEFITS]),
        ),
        top=0, bottom=24,
    )


def _newsletter(t: dict[str, str], on_subscribe) -> ft.Container:
    """Boletín: campo y botón EN UNA SOLA FILA, sin partir el texto del botón."""
    left = ft.Column(
        col={"xs": 12, "md": 6},
        spacing=6,
        controls=[
            ft.Text("Boletín de ofertas", size=22, weight=ft.FontWeight.W_800,
                    font_family=th.FONT_UI_BLACK, color=t["text_primary"]),
            ft.Text("Recibe un 10% de descuento en tu primer pedido y entérate antes "
                    "que nadie de las novedades.", size=13, font_family=th.FONT_UI,
                    color=t["text_secondary"]),
        ],
    )
    email_field = ft.TextField(
        hint_text="tu@email.com",
        expand_loose=True,
        filled=True,
        fill_color=t["bg_subtle"],
        border=ft.NoInputBorder(),
        border_radius=10,
        dense=True,
        height=44,
        color=t["text_primary"],
        hint_style=ft.TextStyle(color=t["text_secondary"], font_family=th.FONT_UI),
        content_padding=ft.Padding(14, 10, 14, 10),
    )
    form = ft.Row(
        col={"xs": 12, "md": 6},
        spacing=10, wrap=True, run_spacing=10,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            email_field,
            ft.Button(
                content=ft.Text("Suscribirme", no_wrap=True, weight=ft.FontWeight.W_600,
                                font_family=th.FONT_UI_SEMI),
                height=44,
                style=ft.ButtonStyle(
                    bgcolor=t["accent_bg"], color=t["accent_fg"],
                    shape=ft.RoundedRectangleBorder(radius=10),
                    padding=ft.Padding.symmetric(horizontal=22, vertical=0)),
                on_click=lambda e: on_subscribe(email_field.value),
            ),
        ],
    )
    return _section(
        ft.Container(
            bgcolor=t["bg_surface"],
            border=ft.Border.all(1, t["border"]),
            border_radius=16,
            padding=ft.Padding(32, 28, 32, 28),
            content=ft.ResponsiveRow(spacing=24, run_spacing=16,
                                     vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                     controls=[left, form]),
        ),
        top=0, bottom=32,
    )


def _footer(t: dict[str, str], on_footer_link) -> ft.Container:
    """Pie de página: marca + 4 columnas de enlaces + línea legal."""
    brand = ft.Column(
        col={"xs": 12, "md": 4},
        spacing=8,
        controls=[
            ft.Row(spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                   controls=[
                       ft.Icon(ft.Icons.MEMORY, size=22, color=t["text_primary"]),
                       ft.Text("Tech Store", size=18, weight=ft.FontWeight.W_800,
                               font_family=th.FONT_UI_BLACK, color=t["text_primary"])]),
            ft.Text("Tu tienda de tecnología de confianza. Precios claros, envío "
                    "rápido y garantía oficial en todos nuestros productos.",
                    size=12, font_family=th.FONT_UI, color=t["text_secondary"],
                    max_lines=3),
        ])
    cols = [
        ft.Column(
            col={"xs": 6, "md": 2},
            spacing=6,
            controls=[
                ft.Text(title, size=13, weight=ft.FontWeight.W_700,
                        font_family=th.FONT_UI_BOLD, color=t["text_primary"]),
                *[ft.Container(
                    content=ft.Text(item, size=12, font_family=th.FONT_UI,
                                    color=t["text_secondary"]),
                    on_click=lambda e, it=item: on_footer_link(it),
                    ink=True,
                  )
                  for item in items]])
        for title, items in FOOTER_COLS
    ]
    bottom = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        wrap=True, run_spacing=8,
        controls=[
            ft.Text("© 2026 Tech Store. Precision Tech Retail.", size=11,
                    font_family=th.FONT_MONO, color=t["text_secondary"]),
            ft.Row(spacing=16, controls=[
                ft.Container(
                    content=ft.Text("Privacidad", size=11, font_family=th.FONT_UI,
                                    color=t["text_secondary"]),
                    on_click=lambda e: on_footer_link("Privacidad"),
                    ink=True,
                ),
                ft.Container(
                    content=ft.Text("Términos", size=11, font_family=th.FONT_UI,
                                    color=t["text_secondary"]),
                    on_click=lambda e: on_footer_link("Términos"),
                    ink=True,
                ),
                ft.Container(
                    content=ft.Text("Cookies", size=11, font_family=th.FONT_UI,
                                    color=t["text_secondary"]),
                    on_click=lambda e: on_footer_link("Cookies"),
                    ink=True,
                ),
            ]),
        ],
    )
    return ft.Container(
        bgcolor=t["bg_subtle"],
        border=ft.Border(top=ft.BorderSide(1, t["border"])),
        padding=ft.Padding(th.CONTENT_PADDING, 36, th.CONTENT_PADDING, 20),
        content=ft.Column(spacing=24, controls=[
            _full_width(ft.ResponsiveRow(spacing=30, run_spacing=20,
                                         vertical_alignment=ft.CrossAxisAlignment.START,
                                         controls=[brand, *cols])),
            _full_width(bottom),
        ]),
    )


# ---------------------------------------------------------------------------
# Ensamblado final de la pantalla
# ---------------------------------------------------------------------------

def build_home_screen(page: ft.Page) -> None:
    """Monta la pantalla principal de Tech Store (solo diseño, sin lógica)."""
    # Estado de la interfaz: qué tema está activo, qué píldora está elegida
    # y el carrito de compras de ESTA sesión (diccionario {id: cantidad}).
    state = {"mode": "dark", "cat": 0, "cart": {}, "search": "", "offers": False}

    # Base de datos SQLite: se inicializa y se migra el catálogo de respaldo
    # (frontend/catalogo.py) la primera vez. INSERT OR IGNORE evita
    # duplicados y sobrescrituras en arranques posteriores.
    productos_db.inicializar_bd()
    productos_db.migrar_catalogo(CATALOGO_PRODUCTOS, EUR_TO_CRC, EUR_TO_USD)

    root_col: ft.Column | None = None

    def _on_search(value: str) -> None:
        state["search"] = value
        render()

    def _show_account(e=None) -> None:
        """Dialog MVP: cuenta de demostración."""
        t = th.THEMES[state["mode"]]
        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Mi cuenta", size=16, weight=ft.FontWeight.BOLD,
                              color=t["text_primary"]),
                content=ft.Text("Sesión de demostración (MVP). Función en desarrollo.",
                                size=13, color=t["text_secondary"]),
                actions=[
                    ft.TextButton("Cerrar",
                                  on_click=lambda e: page.pop_dialog(),
                                  style=ft.TextStyle(color=t["text_secondary"]))
                ],
                bgcolor=t["bg_surface"],
            )
        )

    def _show_favorites(e=None) -> None:
        """Dialog MVP: lista de favoritos vacía."""
        t = th.THEMES[state["mode"]]
        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Favoritos", size=16, weight=ft.FontWeight.BOLD,
                              color=t["text_primary"]),
                content=ft.Text("Aún no has añadido productos a favoritos (base del MVP).",
                                size=13, color=t["text_secondary"]),
                actions=[
                    ft.TextButton("Cerrar",
                                  on_click=lambda e: page.pop_dialog(),
                                  style=ft.TextStyle(color=t["text_secondary"]))
                ],
                bgcolor=t["bg_surface"],
            )
        )

    def _explore_catalog(e=None) -> None:
        """Limpia filtros y muestra todo el catálogo."""
        state["cat"] = 0
        state["search"] = ""
        state["offers"] = False
        render()

    def _show_offers(e=None) -> None:
        """Muestra solo productos con descuento (ofertas de la semana)."""
        state["cat"] = 0
        state["search"] = ""
        state["offers"] = True
        render()

    def _subscribe(email: str) -> None:
        """Valida y confirma la suscripción al boletín (MVP)."""
        t = th.THEMES[state["mode"]]
        if "@" in email and "." in email:
            page.show_dialog(
                ft.AlertDialog(
                    modal=True,
                    title=ft.Text("Gracias", size=16, weight=ft.FontWeight.BOLD,
                                  color=t["text_primary"]),
                    content=ft.Text("Te has suscrito a nuestro boletín de ofertas.",
                                    size=13, color=t["text_secondary"]),
                    actions=[
                        ft.TextButton("Cerrar",
                                      on_click=lambda e: page.pop_dialog(),
                                      style=ft.TextStyle(color=t["text_secondary"]))
                    ],
                    bgcolor=t["bg_surface"],
                )
            )
        else:
            page.show_dialog(
                ft.AlertDialog(
                    modal=True,
                    title=ft.Text("Correo inválido", size=16, weight=ft.FontWeight.BOLD,
                                  color=t["text_primary"]),
                    content=ft.Text("Ingresa una dirección de correo válida.",
                                    size=13, color=t["text_secondary"]),
                    actions=[
                        ft.TextButton("Cerrar",
                                      on_click=lambda e: page.pop_dialog(),
                                      style=ft.TextStyle(color=t["text_secondary"]))
                    ],
                    bgcolor=t["bg_surface"],
                )
            )

    def _footer_link(item: str) -> None:
        """Dialog MVP: enlace del footer en desarrollo."""
        t = th.THEMES[state["mode"]]
        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Enlace en desarrollo", size=16, weight=ft.FontWeight.BOLD,
                              color=t["text_primary"]),
                content=ft.Text(f"La sección «{item}» estará disponible próximamente (MVP).",
                                size=13, color=t["text_secondary"]),
                actions=[
                    ft.TextButton("Cerrar",
                                  on_click=lambda e: page.pop_dialog(),
                                  style=ft.TextStyle(color=t["text_secondary"]))
                ],
                bgcolor=t["bg_surface"],
            )
        )

    def toggle_theme(e: ft.ControlEvent) -> None:
        state["mode"] = "light" if state["mode"] == "dark" else "dark"
        render()

    def select_cat(index: int):
        """Manejador de una píldora: si ya está activa la desactiva (toggle)."""
        def handler(e: ft.ControlEvent) -> None:
            state["cat"] = 0 if state["cat"] == index else index
            render()
        return handler

    def show_all(e: ft.ControlEvent) -> None:
        """Limpia el filtro y muestra todos los productos."""
        state["cat"] = 0
        render()

    # --- Carrito de compras: helpers de sesión (no son funciones públicas) ---

    def _badge_label() -> str:
        """Contador del badge de la cesta: total de UNIDADES en el carrito."""
        return str(carrito.contar_unidades(state["cart"]))

    def close_cart(e=None) -> None:
        """Cierra el diálogo del carrito (si está abierto)."""
        page.pop_dialog()

    def show_cart() -> None:
        """Abre (o reabre) el diálogo del carrito con el contenido actual."""
        t = th.THEMES[state["mode"]]
        page.show_dialog(_build_cart_dialog(t))

    def _add_to_cart(item_id: int) -> None:
        """Agrega un producto al carrito: solo se actualiza el contador
        del badge. El diálogo se abre solo al pulsar el icono de la cesta."""
        if carrito.agregar(state["cart"], productos_db.obtener_todos(), item_id):
            render()

    def _cart_line(t: dict[str, str], linea: dict) -> ft.Row:
        """Fila de un artículo del carrito: nombre, cantidad, subtotal y botones."""
        def _chg(fn):
            def handler(e):
                fn()
                page.pop_dialog()
                render()
                show_cart()
            return handler

        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Image(src=linea["imagen"], width=40, height=40,
                                 fit=ft.BoxFit.COVER, border_radius=8),
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text(linea["nombre"], size=13,
                                        weight=ft.FontWeight.W_600,
                                        font_family=th.FONT_UI_SEMI,
                                        color=t["text_primary"], max_lines=1,
                                        overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(f"{linea['cantidad']} × "
                                        f"{_precio_crc(linea['precio_unitario'])} = "
                                        f"{_precio_crc(linea['subtotal'])}",
                                        size=11, font_family=th.FONT_MONO,
                                        color=t["text_secondary"]),
                                ft.Text(f"{linea['cantidad']} × "
                                        f"{_precio_usd(linea['precio_unitario'])} = "
                                        f"{_precio_usd(linea['subtotal'])}",
                                        size=10, font_family=th.FONT_MONO,
                                        color=t["text_secondary"]),
                            ],
                        ),
                    ],
                ),
                ft.Row(
                    spacing=4,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        # Disminuir: la cantidad nunca baja de 1 (para quitar,
                        # se usa el botón de eliminar).
                        ft.IconButton(ft.Icons.REMOVE, icon_size=16,
                                       icon_color=t["text_secondary"],
                                       hover_color=t["bg_subtle"],
                                       tooltip="Disminuir",
                                       on_click=_chg(lambda pid=linea["id"]:
                                                    carrito.disminuir(state["cart"],
                                                                      productos_db.obtener_todos(), pid))),
                        ft.IconButton(ft.Icons.ADD, icon_size=16,
                                       icon_color=t["text_secondary"],
                                       hover_color=t["bg_subtle"],
                                       tooltip="Aumentar",
                                       on_click=_chg(lambda pid=linea["id"]:
                                                    carrito.incrementar(state["cart"],
                                                                        productos_db.obtener_todos(), pid))),
                        ft.IconButton(ft.Icons.DELETE, icon_size=16,
                                       icon_color=t["alert"],
                                       hover_color=t["bg_subtle"],
                                       tooltip="Eliminar",
                                       on_click=_chg(lambda pid=linea["id"]:
                                                    carrito.eliminar(state["cart"], pid))),
                    ],
                ),
            ],
        )

    def _build_cart_dialog(t: dict[str, str]) -> ft.AlertDialog:
        """Diálogo con el contenido del carrito (o mensaje de carrito vacío)."""
        lineas = carrito.resumen_lineas(state["cart"], productos_db.obtener_todos())
        if lineas:
            total = carrito.calcular_total(state["cart"], productos_db.obtener_todos())
            contenido = ft.Column(
                spacing=10,
                controls=[
                    _cart_line(t, linea) for linea in lineas
                ] + [
                    ft.Divider(height=1, color=t["border"]),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text("Total", size=15, weight=ft.FontWeight.BOLD,
                                    font_family=th.FONT_UI_BOLD,
                                    color=t["text_primary"]),
                            ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.END,
                                spacing=1,
                                controls=[
                                    ft.Text(_precio_crc(total),
                                        size=14, weight=ft.FontWeight.BOLD,
                                        font_family=th.FONT_MONO_BOLD,
                                        color=t["text_primary"]),
                                    ft.Text(_precio_usd(total),
                                        size=12, font_family=th.FONT_MONO,
                                        color=t["text_primary"]),
                                ],
                            ),
                        ],
                    ),
                ],
            )
        else:
            contenido = ft.Text("Tu carrito está vacío", size=14,
                                font_family=th.FONT_UI,
                                color=t["text_secondary"])

        return ft.AlertDialog(
            modal=True,
            title=ft.Text("Tu carrito", size=16, weight=ft.FontWeight.BOLD,
                          font_family=th.FONT_UI_BOLD, color=t["text_primary"]),
            content=contenido,
            actions=[
                ft.TextButton("Cerrar", style=ft.TextStyle(color=t["text_secondary"]),
                              on_click=close_cart),
            ],
            bgcolor=t["bg_surface"],
        )

    def render() -> None:
        """Actualiza el contenido conservando el contenedor y posición de scroll."""
        nonlocal root_col
        t = th.THEMES[state["mode"]]
        page.theme_mode = (ft.ThemeMode.DARK if state["mode"] == "dark"
                           else ft.ThemeMode.LIGHT)
        page.bgcolor = t["bg_main"]
        # STRETCH hace que cada sección reciba el ancho completo de la ventana.
        # Sin él, el Column deja que sus hijos se encogen a su ancho intrínseco
        # y todo queda pegado a la izquierda (con MAX_WIDTH numérico, en
        # cambio, se centra el bloque de ancho limitado).
        controls = [
            _promo_bar(t),
            _header(t, state, toggle_theme, _badge_label(), show_cart, _on_search, _show_account, _show_favorites),
            _hero(t, _explore_catalog, _show_offers),
            _featured_carousel(t, _add_to_cart),
            _stats(t),
            _categories(t, state, select_cat),
            _products(t, _add_to_cart, state["cat"], show_all, state["search"], state["offers"],
                      on_show_all=_explore_catalog),
            _benefits(t),
            _newsletter(t, _subscribe),
            _footer(t, _footer_link),
        ]
        if root_col is None:
            root_col = ft.Column(
                expand=True,
                scroll=ft.ScrollMode.AUTO,
                spacing=0,
                horizontal_alignment=(ft.CrossAxisAlignment.CENTER
                                     if th.MAX_WIDTH is not None
                                     else ft.CrossAxisAlignment.STRETCH),
                controls=controls,
            )
            page.add(root_col)
        else:
            root_col.controls = controls
        page.update()

    # CanvasKit 1.1.4 puede conservar las medidas anteriores de las rejillas
    # responsive; reconstruir las secciones recalcula sus columnas y mantiene
    # la columna raíz para no reiniciar la posición de scroll.
    def _relayout_on_resize(e: ft.ControlEvent) -> None:
        render()

    page.on_resize = _relayout_on_resize

    render()
