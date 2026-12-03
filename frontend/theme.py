# Paleta y medidas de Tech Store (rediseño "Minimalismo Industrial").
# Cambia los valores aquí para personalizar colores y tamaños de toda la app.
# La app tiene DOS temas completos (claro y oscuro). Cada tema es un diccionario
# con las mismas claves; el código lee siempre t["texto_primario"] etc., de modo
# que al cambiar de tema solo hay que elegir otro diccionario.

# --- Tema CLARO: "Aluminio & Cerámica" ---
# --- Tema OSCURO: "Carbono & Titanio" ---
THEMES: dict[str, dict[str, str]] = {
    "light": {
        "bg_main": "#F4F4F5",        # fondo general (aluminio mate)
        "bg_surface": "#FFFFFF",     # tarjetas y encabezado (cerámica pura)
        "bg_subtle": "#E4E4E7",      # superficie secundaria / inputs
        "border": "#D4D4D8",         # bordes finos (1px)
        "text_primary": "#09090B",   # texto principal (obsidiana)
        "text_secondary": "#71717A", # texto secundario (gris industrial)
        "accent_bg": "#18181B",      # botones y acentos (casi negro)
        "accent_fg": "#FFFFFF",      # texto sobre el acento
        "alert": "#D97706",          # ámbar cobrizo (ofertas, estrellas)
    },
    "dark": {
        "bg_main": "#09090B",        # fondo general (negro carbono profundo)
        "bg_surface": "#121215",     # tarjetas y encabezado (grafito mate)
        "bg_subtle": "#1C1C21",      # superficie secundaria / inputs (titanio oscuro)
        "border": "#27272A",         # bordes finos (1px)
        "text_primary": "#FAFAFA",   # texto principal (blanco titanio)
        "text_secondary": "#A1A1AA", # texto secundario (gris metálico)
        "accent_bg": "#FAFAFA",      # botones y acentos (casi blanco)
        "accent_fg": "#09090B",      # texto sobre el acento
        "alert": "#F59E0B",          # ámbar cálido sutil (ofertas, estrellas)
    },
}

# --- Tipografías (archivos .ttf dentro de assets/fonts/) ---
# Flutter no empareja bien los pesos cuando todos comparten un solo nombre de
# familia, así que cada peso se registra con su propio nombre. Por eso el texto
# normal usa "Inter Regular" y los títulos usan "Inter Bold" etc.
# Los nombres deben coincidir EXACTAMENTE con los de main.py (page.fonts).
FONT_UI = "Inter Regular"        # texto normal
FONT_UI_MED = "Inter Medium"     # etiquetas y títulos pequeños
FONT_UI_SEMI = "Inter SemiBold"  # títulos de tarjeta
FONT_UI_BOLD = "Inter Bold"      # títulos de sección
FONT_UI_BLACK = "Inter ExtraBold"  # titular del hero
FONT_MONO = "JetBrains Mono Regular"  # precios, specs, contadores
FONT_MONO_MED = "JetBrains Mono Medium"
FONT_MONO_BOLD = "JetBrains Mono Bold"

# --- Medidas ---
# Ancho del contenido de la página. None = sin tope: las secciones llenan todo
# el ancho de la ventana (solo queda el margen lateral de CONTENT_PADDING).
# Si pones un número (por ejemplo 1240), el contenido se limita a ese ancho y
# queda centrado en la pantalla. Es la única perilla para cambiar esto.
MAX_WIDTH = None
CARD_THUMB_HEIGHT = 150   # alto del recuadro de la imagen del producto
CONTENT_PADDING = 40      # margen lateral de las secciones de la página
