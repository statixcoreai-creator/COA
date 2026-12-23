# Catálogo temporal de productos de Tech Store — RESPALDO DE LA MIGRACIÓN.
#
# ⚠️ Este catálogo YA NO es la fuente activa de datos: los productos ahora
# viven en SQLite (database/techstore.db, módulo database/productos_db.py).
# Este archivo se conserva SOLO como respaldo para la migración inicial:
# database/productos_db.py.migrar_catalogo() lo lee la primera vez y luego
# ya no se usa. Si editas productos, hazlo en la base de datos (o aquí y
# borrando la BD para re-migrar, lo que perdería cualquier cambio posterior).
#
# Aquí viven los DATOS de los productos, separados de la interfaz.
# Para personalizar cualquier producto, edita su diccionario aquí abajo:
#   nombre, categoria, descripcion, specs, precio, precio_anterior,
#   descuento, etiqueta, destacado, col, imagen e icon.
#
# Claves de cada producto:
#   id             -> entero único 1..25 (no repetir números)
#   nombre         -> nombre visible en la tarjeta
#   categoria      -> debe coincidir con una de NAV_LINKS de home_screen.py
#   descripcion    -> texto breve comercial (aún no se muestra en la tarjeta)
#   specs          -> línea técnica corta que se ve bajo el nombre
#   precio         -> número en EUR (ej. 1099.0); al migrar se convierte a
#                     colones y dólares con las tasas de home_screen.py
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
    {"id": 4, "nombre": "Teclado Mecánico K8", "categoria": "Teclados",
     "descripcion": "Switches intercambiables al gusto sin soldar nada.",
     "specs": "Hot-swappable · Switches Brown", "precio": 89.0,
     "precio_anterior": None, "descuento": None, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.6 (98)",
     "imagen": "images/productos/teclado-k8.png", "icon": ft.Icons.KEYBOARD},
    # 5. Ratón inalámbrico
    {"id": 5, "nombre": "Ratón Inalámbrico M3", "categoria": "Teclados",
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
    # 8. Monitor
    {"id": 8, "nombre": 'Monitor 24" 100Hz', "categoria": "Monitores",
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
    # 11. SSD externo
    {"id": 11, "nombre": "SSD Externo X500", "categoria": "Almacenamiento",
     "descripcion": "Copia pelis y juegos completos en segundos.",
     "specs": "1TB · USB-C 3.2 · 1050 MB/s", "precio": 109.0,
     "precio_anterior": 139.0, "descuento": 22, "etiqueta": None,
     "destacado": True, "col": 3,
     "rating": "4.7 (58)",
     "imagen": "images/productos/ssd-x500.png", "icon": ft.Icons.STORAGE},
    # 12. Router wifi
    {"id": 12, "nombre": "Router WiFi 6E Ax9000", "categoria": "Redes",
     "descripcion": "WiFi sin cortes para toda la casa con varias plantas.",
     "specs": "WiFi 6E · Tri-banda · 6 antenas", "precio": 189.0,
     "precio_anterior": None, "descuento": None, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.3 (23)",
     "imagen": "images/productos/router-wifi6.png", "icon": ft.Icons.WIFI},
    # 13. Smartwatch
    {"id": 13, "nombre": "Smartwatch Fit Pro", "categoria": "Wearables",
     "descripcion": "Salud y notificaciones en la muñeca con pantalla AMOLED.",
     "specs": "AMOLED · GPS · 14 días batería", "precio": 149.0,
     "precio_anterior": 179.0, "descuento": 17, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.6 (112)",
     "imagen": "images/productos/smartwatch-fit.png", "icon": ft.Icons.WATCH},
    # --- 12 productos nuevos (id 14..25) ---
    # 14. Portátil gaming
    {"id": 14, "nombre": "Portátil Gaming Titan", "categoria": "Portátiles",
     "descripcion": "Potencia bruta para jugar a todo en ultra sin compromisos.",
     "specs": "RTX 4070 · 32GB · 1TB SSD", "precio": 1499.0,
     "precio_anterior": 1799.0, "descuento": 17, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.7 (89)",
     "imagen": "images/productos/laptop-gaming.png", "icon": ft.Icons.LAPTOP},
    # 15. Monitor ultrawide
    {"id": 15, "nombre": "Monitor Ultrawide 34\"", "categoria": "Monitores",
     "descripcion": "Inmersión total con panel curvo y colores precisos.",
     "specs": "34\" WQHD · 144Hz · 1ms", "precio": 449.0,
     "precio_anterior": 549.0, "descuento": 18, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.6 (74)",
     "imagen": "images/productos/monitor-ultrawide.png", "icon": ft.Icons.MONITOR},
    # 16. Smartphone gama alta
    {"id": 16, "nombre": "Smartphone Ultra S", "categoria": "Smartphones",
     "descripcion": "Cámara profesional y rendimiento sin límites en tu bolsillo.",
     "specs": "6.7\" AMOLED · 512GB · 200MP", "precio": 999.0,
     "precio_anterior": 1199.0, "descuento": 17, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.8 (203)",
     "imagen": "images/productos/smartphone-pro.png", "icon": ft.Icons.SMARTPHONE},
    # 17. Smartwatch deportivo
    {"id": 17, "nombre": "Smartwatch Sport X", "categoria": "Wearables",
     "descripcion": "Tu entrenador personal en la muñeca con GPS de precisión.",
     "specs": "GPS · Pulsera cardio · 10 días", "precio": 199.0,
     "precio_anterior": 249.0, "descuento": 20, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.5 (91)",
     "imagen": "images/productos/smartwatch-runner.png", "icon": ft.Icons.WATCH},
    # 18. Altavoz portátil premium
    {"id": 18, "nombre": "Altavoz Boom Box", "categoria": "Audio",
     "descripcion": "Sonido potente y grave profundo para cualquier fiesta.",
     "specs": "60 W · 20h batería · IP67", "precio": 129.0,
     "precio_anterior": 159.0, "descuento": 19, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.7 (156)",
     "imagen": "images/productos/altavoz-encore.png", "icon": ft.Icons.SPEAKER},
    # 19. Micrófono para streaming
    {"id": 19, "nombre": "Micrófono Stream Pro", "categoria": "Audio",
     "descripcion": "Voz cristalina y cancelación de ruido para tus directos.",
     "specs": "Condensador · USB · Patrón cardioide", "precio": 119.0,
     "precio_anterior": 149.0, "descuento": 20, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.6 (63)",
     "imagen": "images/productos/microfono-streamer.png", "icon": ft.Icons.MIC},
    # 20. Teclado compacto 60%
    {"id": 20, "nombre": "Teclado Compacto 60", "categoria": "Teclados",
     "descripcion": "Mínimo espacio, máxima diversión: switches lineales suaves.",
     "specs": "60% · Hot-swappable · RGB", "precio": 79.0,
     "precio_anterior": 99.0, "descuento": 20, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.4 (48)",
     "imagen": "images/productos/teclado-60.png", "icon": ft.Icons.KEYBOARD},
    # 21. Ratón ergonómico vertical
    {"id": 21, "nombre": "Ratón Vertical Ergo", "categoria": "Teclados",
     "descripcion": "Adiós a la fatiga: diseño vertical que cuida tu muñeca.",
     "specs": "Inalámbrico · 4000 DPI · 6 botones", "precio": 49.0,
     "precio_anterior": 69.0, "descuento": 29, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.5 (82)",
     "imagen": "images/productos/raton-ergo.png", "icon": ft.Icons.MOUSE},
    # 22. SSD interno NVMe
    {"id": 22, "nombre": "SSD Interno NVMe 2TB", "categoria": "Almacenamiento",
     "descripcion": "Velocidad extrema para arrancar y cargar en un instante.",
     "specs": "2TB · PCIe 4.0 · 7000 MB/s", "precio": 179.0,
     "precio_anterior": 229.0, "descuento": 22, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.8 (134)",
     "imagen": "images/productos/ssd-interno.png", "icon": ft.Icons.STORAGE},
    # 23. Router malla WiFi
    {"id": 23, "nombre": "Router Malla WiFi 7", "categoria": "Redes",
     "descripcion": "Cobertura total en toda la casa sin puntos muertos.",
     "specs": "WiFi 7 · Tri-banda · 3 nodos", "precio": 299.0,
     "precio_anterior": 379.0, "descuento": 21, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.6 (57)",
     "imagen": "images/productos/router-malla.png", "icon": ft.Icons.WIFI},
    # 24. Hub USB-C multipuerto
    {"id": 24, "nombre": "Hub USB-C 8 en 1", "categoria": "Accesorios",
     "descripcion": "Un solo cable para conectar todo tu escritorio.",
     "specs": "8 puertos · 100W PD · 4K HDMI", "precio": 59.0,
     "precio_anterior": 79.0, "descuento": 25, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.4 (39)",
     "imagen": "images/productos/hub-usb.png", "icon": ft.Icons.USB},
    # 25. Tablet para dibujo
    {"id": 25, "nombre": "Tablet Dibujo Pro", "categoria": "Accesorios",
     "descripcion": "Crea donde quieras con lápiz óptico de 8192 niveles.",
     "specs": "11\" · 120Hz · Lápiz incluido", "precio": 349.0,
     "precio_anterior": 429.0, "descuento": 19, "etiqueta": None,
     "destacado": False, "col": 3,
     "rating": "4.7 (108)",
     "imagen": "images/productos/tablet-dibujo.png", "icon": ft.Icons.TABLET},
]
