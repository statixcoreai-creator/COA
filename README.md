# Tech Store

Tienda web de productos tecnológicos construida con Python y Flet.
Proyecto del curso COA de Desarrollo de Software con Inteligencia Artificial.

## Cómo ejecutar

```bash
python -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py                   # abre en el navegador en http://127.0.0.1:8550
```

Para detenerlo: `Ctrl` + `C` en la terminal. Si editas algo dentro de `frontend/`,
hay que parar y volver a lanzar `python main.py` (no se refresca solo).

## Estructura

| Carpeta | Para qué es |
| --- | --- |
| `frontend/` | La interfaz Flet. `home_screen.py` arma la pantalla y `theme.py` guarda los colores, las fuentes y las medidas. |
| `backend/` | Lógica de negocio: carrito de compras en memoria (`backend/carrito.py`), sin persistencia todavía. |
| `database/` | Acceso a datos (todavía vacío; futuro SQLite). |
| `assets/images/` | Imágenes. `assets/techstore-design-1.html` es la maqueta aprobada: ábrela en el navegador para verla y editarla. |
| `assets/fonts/` | Los archivos `.ttf` de las fuentes (Inter y JetBrains Mono). `main.py` los registra al arrancar. |
| `main.py` | Punto de entrada. Aquí se declara que la app abre en el navegador y se registran las fuentes. |

## Los dos temas

La app tiene **tema claro ("Aluminio & Cerámica") y tema oscuro ("Carbono &
Titanio")**. El botón del sol/luna, en el header, los alterna. Cada tema es un
diccionario con las mismas claves dentro de `frontend/theme.py` (`THEMES`), y
el código lee siempre `t["text_primary"]`, `t["border"]` etc. (todas en
inglés), de modo que al cambiar de tema solo cambia el diccionario que se usa.

## Dónde cambiar el aspecto

- **Colores:** `frontend/theme.py`, dentro de `THEMES` (claro y oscuro). Cada
  clave está comentada indicando para qué se usa.
- **Fuentes:** los nombres que se usan en la interfaz están en `theme.py`
  (`FONT_UI`, `FONT_MONO`, ...) y los archivos `.ttf` viven en `assets/fonts/`.
  `main.py` los registra con `page.fonts`.
- **Medidas:** en `theme.py`: `MAX_WIDTH` (el ancho del contenido; `None`
  significa **sin tope**, las secciones llenan toda la ventana. Si pones un
  número como `1240`, el contenido se limita a ese ancho y queda centrado),
  `CARD_THUMB_HEIGHT` (alto del recuadro de la imagen) y `CONTENT_PADDING`
  (margen lateral de las secciones).
- **Textos y datos de muestra** (barra de promo, enlaces, métricas,
  beneficios y columnas del pie): las listas `PROMO_TEXT`, `NAV_LINKS`,
  `STATS`, `BENEFITS` y `FOOTER_COLS` al principio de
  `frontend/home_screen.py`.
- **Productos:** viven en `frontend/catalogo.py`, en la lista
  `CATALOGO_PRODUCTOS` (13 productos). En cada producto puedes cambiar el
  nombre, la specs, el precio, el precio tachado, la insignia, la valoración,
  el icono y la imagen (`"imagen"` es una ruta relativa dentro de `assets/`).
- **Qué tan ancho ocupa cada tarjeta:** en `CATALOGO_PRODUCTOS`, la clave
  `"col"` dice cuántas de las 12 columnas ocupa en escritorio.
- **Carrusel de destacados:** la sección "Productos destacados" usa los
  productos con `"destacado": true`. Los botones «←» y «→» mueven el carrusel
  con un desplazamiento de 400 px por clic (`scroll_pos["x"] ± 400` en
  `_featured_carousel()` de `frontend/home_screen.py`). Ojo: en Flet 1.1.4
  `scroll_to` es asíncrona y debe llamarse con `await`, o el movimiento nunca
  ocurre.

> Nota: el catálogo y la interfaz usan datos de muestra. Ya existe el **carrito de compras** en memoria (`backend/carrito.py`, sin persistencia todavía). Búsqueda, login y base de datos SQLite siguen sin implementar.

