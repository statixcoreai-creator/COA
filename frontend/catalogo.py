# Catálogo temporal de productos de Tech Store.
#
# Aquí viven los DATOS de los productos, separados de la interfaz.
# Para personalizar cualquier producto, edita su diccionario aquí abajo:
#   nombre, categoria, descripcion, specs, precio, precio_anterior,
#   descuento, etiqueta, destacado, col, imagen e icon.
#
# Este catálogo es TEMPORAL: más adelante vendrá desde backend/ y SQLite,
# pero la interfaz seguirá leyendo la misma lista de diccionarios.
#
# Claves de cada producto:
#   id             -> entero único 1..13 (no repetir números)
#   nombre         -> nombre visible en la tarjeta
#   categoria      -> debe coincidir con una de NAV_LINKS de home_screen.py
#   descripcion    -> texto breve comercial (aún no se muestra en la tarjeta)
#   specs          -> línea técnica corta que se ve bajo el nombre
#   precio         -> número (ej. 1099.0); la interfaz lo pinta "1.099 €"
#   precio_anterior-> número o None; si hay, sale tachado junto al precio
#   descuento      -> entero o None; si hay, la insignia muestra "-X%"
#   etiqueta       -> texto o None (ej. "Nuevo"); solo se ve si NO hay descuento
#   rating         -> valoración mostrada en la tarjeta (ej. "4.8 (214)")
#   destacado      -> True/False (los 5 primeros son True; aún no cambia la UI)
#   col            -> columnas de 12 que ocupa la tarjeta (6 o 3)
#   imagen         -> ruta relativa servida desde assets/, ej. "images/x.svg";
#                     para cambiarla por un JPG/PNG/WebP solo edita esta ruta
#   icon           -> icono de respaldo si la imagen no carga

import flet as ft

# Los 5 primeros son los destacados (destacado=True). El resto, False.
CATALOGO_PRODUCTOS = [
    # 1. Portátil (ocupa media fila: col=6)
    {"id": 1, "nombre": "Portátil Zenith 14", "categoria": "Portátiles",
     "descripcion": "Rendimiento profesional en un chasis fino y ligero.",
     "specs": "M3 Max · 16GB · 512GB SSD", "precio": 1099.0,
     "precio_anterior": 1299.0, "descuento": 15, "etiqueta": None,
     "destacado": True, "col": 6,
     "rating": "4.8 (214)",
     "imagen": "images/productos/laptop-zenith.png", "icon": ft.Icons.LAPTOP},
    # 2. Smartphone
    {"id": 2, "nombre": "Smartphone Nova X", "categoria": "Smartphones",
     "descripcion": "Pantalla OLED de 120 Hz con batería para dos días.",
     "specs": "OLED 120Hz · 256GB", "precio": 799.0,
     "precio_anterior": 899.0, "descuento": None, "etiqueta": "Nuevo",
     "destacado": True, "col": 3,
     "rating": "4.7 (132)",
     "imagen": "images/productos/smartphone-nova.png", "icon": ft.Icons.SMARTPHONE},
    # 3. Auriculares con cancelación de ruido
    {"id": 3, "nombre": "Auriculares ANC Pro", "categoria": "Audio",
     "descripcion": "Silencio total con cancelación de ruido adaptativa.",
     "specs": "Cancelación de ruido · 40h", "precio": 149.0,
     "precio_anterior": 199.0, "descuento": 25, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.9 (341)",
     "imagen": "images/productos/auriculares-anc.png", "icon": ft.Icons.HEADPHONES},
    # 4. Teclado mecánico
    {"id": 4, "nombre": "Teclado Mecánico K8", "categoria": "Accesorios",
     "descripcion": "Switches intercambiables al gusto sin soldar nada.",
     "specs": "Hot-swappable · Switches Brown", "precio": 89.0,
     "precio_anterior": None, "descuento": None, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.6 (98)",
     "imagen": "images/productos/teclado-k8.png", "icon": ft.Icons.KEYBOARD},
    # 5. Ratón inalámbrico
    {"id": 5, "nombre": "Ratón Inalámbrico M3", "categoria": "Accesorios",
     "descripcion": "Precisión de gaming con forma ergonómica.",
     "specs": "Sensor 26K DPI · Ergonómico", "precio": 39.0,
     "precio_anterior": 49.0, "descuento": 20, "etiqueta": None,
     "destacado": True, "col": 3,
     "rating": "4.5 (76)",
     "imagen": "images/productos/raton-m3.png", "icon": ft.Icons.MOUSE},
    # --- A partir de aquí, productos ya NO destacados ---
    # 6. Altavoz bluetooth (JBL PartyBox con micro)
    {"id": 6, "nombre": "JBL PartyBox Encore", "categoria": "Audio",
     "descripcion": "Potente altavoz Bluetooth con micrófono incluido y asa de transporte.",
     "specs": "100 W · Micrófono inalámbrico · Asa", "precio": 179.0,
     "precio_anterior": 229.0, "descuento": 22, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.8 (210)",
     "imagen": "images/productos/altavoz-go.png", "icon": ft.Icons.SPEAKER},
    # 7. Consola portátil (la foto muestra un mando con pantalla integrada)
    {"id": 7, "nombre": "GamePad Portable 7", "categoria": "Gaming",
     "descripcion": "Consola portátil con pantalla integrada y gatillos Hall Effect.",
     "specs": "Pantalla 7\" · Hall Effect · 5000 mAh", "precio": 199.0,
     "precio_anterior": 249.0, "descuento": 20, "etiqueta": None,
     "destacado": True, "col": 3,
     "rating": "4.8 (155)",
     "imagen": "images/productos/mando-gamepad.png", "icon": ft.Icons.SPORTS_ESPORTS},
    # 8. Monitor (categoría "Portátiles" como en el diseño original)
    {"id": 8, "nombre": 'Monitor 24" 100Hz', "categoria": "Portátiles",
     "descripcion": "Fluidez de 100 Hz con color Full HD de alto rango dinámico.",
     "specs": "FHD 100Hz · HDR", "precio": 189.0,
     "precio_anterior": 229.0, "descuento": 17, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.7 (89)",
     "imagen": "images/productos/monitor-qhd.png", "icon": ft.Icons.MONITOR},
    # --- 5 productos nuevos (mismas categorías que ya existen) ---
    # 9. Auriculares gaming (Gaming)
    {"id": 9, "nombre": "Auriculares Gaming H7", "categoria": "Gaming",
     "descripcion": "Sonido envolvente 7.1 con micrófono desmontable.",
     "specs": "7.1 Surround · Micrófono desmontable", "precio": 99.0,
     "precio_anterior": 129.0, "descuento": 23, "etiqueta": None,
     "destacado": True, "col": 3,
     "rating": "4.6 (77)",
     "imagen": "images/productos/auriculares-gaming-h7.png", "icon": ft.Icons.HEADSET},
    # 10. Webcam (Accesorios)
    {"id": 10, "nombre": "Webcam 4K Ultra", "categoria": "Accesorios",
     "descripcion": "Imagen nítida en 4K con corrección automática de luz.",
     "specs": "4K UHD · Autofoco · HDR", "precio": 119.0,
     "precio_anterior": None, "descuento": None, "etiqueta": "Nuevo",
     "destacado": False, "col": 3,
     "rating": "4.5 (41)",
     "imagen": "images/productos/webcam-4k.png", "icon": ft.Icons.CAMERA},
    # 11. SSD externo (Accesorios)
    {"id": 11, "nombre": "SSD Externo X500", "categoria": "Accesorios",
     "descripcion": "Copia pelis y juegos completos en segundos.",
     "specs": "1TB · USB-C 3.2 · 1050 MB/s", "precio": 109.0,
     "precio_anterior": 139.0, "descuento": 22, "etiqueta": None,
     "destacado": True, "col": 3,
     "rating": "4.7 (58)",
     "imagen": "images/productos/ssd-x500.png", "icon": ft.Icons.STORAGE},
    # 12. Router wifi (Accesorios)
    {"id": 12, "nombre": "Router WiFi 6E Ax9000", "categoria": "Accesorios",
     "descripcion": "WiFi sin cortes para toda la casa con varias plantas.",
     "specs": "WiFi 6E · Tri-banda · 6 antenas", "precio": 189.0,
     "precio_anterior": None, "descuento": None, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.3 (23)",
     "imagen": "images/productos/router-wifi6.png", "icon": ft.Icons.WIFI},
    # 13. Smartwatch (Smartphones)
    {"id": 13, "nombre": "Smartwatch Fit Pro", "categoria": "Smartphones",
     "descripcion": "Salud y notificaciones en la muñeca con pantalla AMOLED.",
     "specs": "AMOLED · GPS · 14 días batería", "precio": 149.0,
     "precio_anterior": 179.0, "descuento": 17, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.6 (112)",
     "imagen": "images/productos/smartwatch-fit.png", "icon": ft.Icons.WATCH},
]
