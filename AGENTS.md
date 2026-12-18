# AGENTS.md — Reglas permanentes de desarrollo COA (Tech Store)

**Lee este archivo completo antes de tocar el proyecto.** Es la fuente principal de
las instrucciones permanentes de desarrollo. Confirma brevemente que lo leíste antes
de continuar. Si no puedes acceder a él, informa del problema y detente antes de
realizar cualquier modificación.

## Quién es el agente

En VS Code, el agente de programación es **GitHub Copilot en modo Agente** (con el
LLM Gateway local `RadixArk/Qwen3.8-Flash-Next-NVFP4`). Si otro agente de código
(OpenCode u otro) interviene sobre este repositorio, debe respetar exactamente las
mismas reglas de este documento. El estudiante revisa los cambios en *Source
Control* antes de guardarlos, y **él dirige el proyecto y toma las decisiones
finales**.

## Regla de proceso obligatoria: primero el plan, después el código

Nada de editar, crear o borrar archivos del proyecto, ni ejecutar comandos que lo
modifiquen, sin un plan que el estudiante haya aprobado de forma **explícita**
("hazlo", "implementa", "empieza", "sigue"). El flujo es:

1. Entender y diagnosticar **solo leyendo**.
2. Proponer el plan por escrito.
3. Discutir dudas y decisiones con el estudiante.
4. **Pedir autorización explícita** para ejecutar.
5. Recién entonces, ejecutar.

Aprobar un plan no es cheque en blanco: no autoriza cambios extra fuera de él.
Nada de "de paso": ni mejoras no pedidas, ni refactors no solicitados, ni
funcionalidades de clases futuras. Los artefactos temporales (sondeos, logs,
capturas) van a la carpeta de la sesión o `/tmp`, **nunca** dentro del repositorio.

## Stack fijado (no cambiar sin autorización)

- **Python + Flet**, con la versión fijada a **`flet==1.1.4`** en `requirements.txt`.
  Todo el diseño actual depende de detalles de esa versión: el motor
  `web_renderer=ft.WebRenderer.CANVAS_KIT` (el predeterminado `skwasm` se bloquea
  con ciertas extensiones de Chrome), `ft.NoInputBorder()` (el enum `ft.InputBorder`
  viene vacío en 1.1.4) y el bug por el que hay que mantener `page.on_resize`.
- No subas ni bajes la versión de Flet sin autorización explícita del estudiante,
  y sin revisar la UI completa después del cambio.
- El venv del proyecto es `.venv/` (Linux/macOS: `source .venv/bin/activate`).
- Ejecutar la app: `python main.py` → abre `http://127.0.0.1:8550/`. Detener:
  `Ctrl+C`. Tras editar `frontend/` o `main.py`, hay que parar y relanzar (Flet no
  se refresca solo).

## Arquitectura (monolito modular) — no adelantar clases futuras

```text
├── frontend/     # Interfaz Flet: pantallas y componentes (home_screen.py, theme.py)
├── backend/      # Lógica de negocio (paquete Python vacío por ahora)
├── database/     # Acceso a datos y futura SQLite (paquete Python vacío por ahora)
├── assets/       # Imágenes, fuentes (.ttf) y la maqueta aprobada techstore-design-1.html
├── main.py       # Punto de entrada: arranca la app en el navegador
├── requirements.txt · README.md · .gitignore
```

- `backend/` y `database/` ya son paquetes de Python (`__init__.py`): basta con
  crear módulos dentro e importarlos como `backend.xxx` / `database.xxx`. No los
  rellenes antes de tiempo.
- `frontend/home_screen.py`: la única función pública es `build_home_screen(page)`;
  las que empiezan con `_` son internas del archivo. Toda sección nueva debe pasar
  por el helper `_section()` (aplica `CONTENT_PADDING` y `_full_width()`).
- `frontend/theme.py`: TODOS los colores viven en `THEMES` (dos diccionarios
  `light`/`dark` con las mismas 9 claves: `bg_main`, `bg_surface`, `bg_subtle`,
  `border`, `text_primary`, `text_secondary`, `accent_bg`, `accent_fg`, `alert`).
  No uses literales de color dentro de los widgets. Las medidas son `MAX_WIDTH`,
  `CARD_THUMB_HEIGHT` y `CONTENT_PADDING`.
- El responsive usa `ft.ResponsiveRow` (12 columnas) con `col={"xs":..., "sm":...,
  "md":..., "lg":...}`. No existen constantes tipo `COL_FULL`/`COL_HALF`.
- La app arranca en **tema oscuro**; el toggle llama a `render()` que reconstruye la
  pantalla y ajusta `page.theme_mode` y `page.bgcolor`.
- Las píldoras de categorías **filtran por categoría** (clic activa/desactiva el filtro; «Ver todo el catálogo» lo limpia). Implementado en `frontend/home_screen.py` (`_products` con `state["cat"]`). No lo marques como bug.
- No implementes funcionalidades de clases futuras (búsqueda, carrito, login,
  SQLite, APIs, etc.) salvo indicación explícita. El orden lo define el avance del
  grupo. No cambies nombres de carpetas sin razón respaldada por el curso.

## Las 16 reglas permanentes de desarrollo

1. **Implementa exclusivamente lo solicitado.** Limita cada intervención al
   objetivo de la instrucción y a los archivos necesarios para cumplirla.
2. **Utiliza soluciones sencillas, profesionales y mantenibles.** Código claro con
   nombres descriptivos, adecuado para estudiantes que aprenden. Evita complejidad
   innecesaria (patrones de diseño, clases o dependencias que no hacen falta).
3. **No agregues funcionalidades ni optimizaciones sin autorización.** Si ves una
   mejora fuera del alcance, menciónala brevemente, pero no la implementes.
4. **Evita investigaciones extensas y verificaciones repetitivas.** Consulta solo lo
   necesario. No repitas comandos, inspecciones o diagnósticos sin razón concreta.
5. **No instales dependencias innecesarias.** Respeta la versión de Flet instalada
   (`1.1.4`). Si hace falta una dependencia nueva, explica por qué y pide
   autorización antes. Las dependencias van en `.venv` y quedan registradas en
   `requirements.txt`.
6. **Reutiliza el código existente.** Antes de crear un componente o función,
   comprueba si ya existe. No reconstruyas archivos completos si basta un cambio
   puntual.
7. **Evita duplicar código (DRY razonable).** Extrae funciones o componentes
   reutilizables cuando sean útiles, sin introducir estructuras complicadas solo
   para reducir líneas.
8. **Limita los intentos de corrección.** Si un error persiste tras dos intentos
   razonables, detente e informa qué ocurrió, qué intentaste y qué falta resolver.
9. **Verifica con el navegador solo cuando aporte.** El MCP de **Playwright** está
   configurado en este workspace (solo en esta máquina, no está en Git). Úsalo para
   comprobar el resultado de los cambios y detectar errores de consola; no para
   auditar todo el proyecto en cada tarea. La comprobación definitiva la hace el
   estudiante manualmente. Las capturas van a `.playwright-mcp/` (ya ignorado) o a
   la carpeta de la sesión, nunca al repositorio.
10. **Conserva las funcionalidades existentes.** No cambies diseño, navegación ni
    lógica que ya funcionan, salvo que la tarea lo requiera. Evita regresiones.
11. **Separa correctamente las responsabilidades.** Interfaz en `frontend/`, lógica
    en `backend/`, datos en `database/`, recursos en `assets/`. Nuevos módulos solo
    cuando sean necesarios y estén dentro del alcance autorizado.
12. **Protege el proyecto y la información privada.** Nunca incluyas contraseñas,
    credenciales ni claves API reales en el código, los registros o GitHub. No
    ejecutes comandos destructivos ni publiques cambios sin autorización. Antes de
    un `git add`, revisa que no queden `.env`, `.venv`, `.playwright-mcp/` ni
    apuntes personales. No hagas commits ni push automáticos.
13. **Indica dónde realizaste los cambios.** Al finalizar, identifica rutas de
    archivos, clases o funciones modificadas y líneas aproximadas. Indica también
    archivos creados o eliminados.
14. **Facilita la modificación manual.** Usa constantes o configuraciones
    descriptivas para colores, tamaños, posiciones, opacidades, textos e imágenes.
    Explica dónde están, qué valores pueden cambiarse y qué efecto tendrá cada
    cambio, para que el estudiante personalice el proyecto sin depender de la IA.
15. **Detente al completar la tarea.** Entrega un resumen breve de los cambios y las
    comprobaciones pendientes. No continúes con otras funcionalidades ni realices
    commits ni push automáticos.
16. **Compatibilidad estricta con Flet 1.1.4.** Los modelos de IA mezclan sintaxis
    de distintas versiones de Flet, y eso ya causó errores aquí. Por tanto:
    - Cuando la tarea involucre componentes nuevos o dudosos de Flet, consulta
      documentación oficial de **la versión instalada (1.1.4)**; si hay MCP de
      Context7 disponible, úsalo pidiendo explícitamente documentación de Flet
      1.1.4. La documentación de otras versiones **no** es referencia definitiva.
    - Verifica los componentes dudosos directamente contra la librería instalada
      (por ejemplo: `.venv/bin/python -c "import flet; print(hasattr(flet, '...'))"`).
    - Realiza comprobaciones técnicas breves de sintaxis, importaciones,
      parámetros y construcción de controles cuando corresponda. No sustituyas
      estas comprobaciones por suposiciones.
    - Reutiliza componentes cuya compatibilidad ya fue comprobada.
    - No instales, actualices ni desinstales dependencias sin autorización.
    - No exijas consultas innecesarias cuando la tarea no involucre componentes
      nuevos ni incompatibilidades.
17. **Reinicia la app y verifica con Playwright tras cada cambio.** Después de
    editar `frontend/` o `main.py`, detén la app (`Ctrl+C` en la terminal donde
    corre `python main.py`) y relánzala. Luego usa el MCP de **Playwright** para
    comprobar que los cambios son efectivos: carga la página, interactúa con los
    elementos modificados y verifica que el resultado coincide con lo esperado.
    Si el hot-reload está disponible y funciona, úsalo para no reiniciar
    manualmente, pero siempre verifica el resultado con Playwright.

## Cómo verificar (visual, con números concretos)

No existen linters, formateadores ni pruebas automatizadas en el curso. La
verificación es visual, pero con medidas, no "lo veo bien":

- **Sin scroll horizontal** (Playwright): ejecutar en la página
  `() => ({ iw: innerWidth, scrollW: document.documentElement.scrollWidth })`;
  debe dar `iw === scrollW` en anchos de prueba (1920, 1440, 760, 390 px). Abre
  contextos con `viewport` fijo (`browser.newContext`) y lee `innerWidth` en cada
  uno; `setViewportSize` no siempre coincide con lo que Flet ve.
- **Fuentes servidas**: `curl -I http://127.0.0.1:8550/fonts/...` debe responder
  `200` y `content-type: font/ttf`.
- **Toggle de tema** funcionando en los dos sentidos y badge de la cesta visible.

## Confirmación obligatoria al terminar cada tarea

Al cerrar cualquier tarea, el agente debe informar:

- Archivos creados o modificados (con rutas) y líneas aproximadas de los cambios.
- Funciones/constantes importantes y qué valores puede ajustar el estudiante a mano
  y con qué efecto.
- Comprobaciones técnicas realmente realizadas y sus resultados.
- Comprobaciones **pendientes** y cómo puede verificarlas el estudiante.
- Confirmación expresa de que leyó este `AGENTS.md` y respetó las 16 reglas;
  cualquier incumplimiento, limitación o comprobación pendiente se declara.
- **No se admiten confirmaciones falsas**: informa solo lo que realmente hiciste.

## Contexto adicional

- El apunte completo del curso (`COA_02_Prompt_Contexto_Estudiante.md`) y los
  apuntes de prompts viven solo en la máquina del estudiante (están en
  `.gitignore`). Este `AGENTS.md` es la fuente compartida de reglas dentro del
  repositorio.
- El repositorio remoto es un GitHub **privado**: `https://github.com/statixcoreai-creator/COA`, rama `master`. No hay CI ni automatización; la verificación es manual.
