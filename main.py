# Punto de entrada de la aplicación Tech Store.
#
# Ejecutar de CUALQUIERA de estas dos formas (ambas abren la app en el navegador):
#   .venv/bin/python main.py
#   .venv/bin/flet run main.py
#
# El modo "página web" se declara aquí (view=WEB_BROWSER), así que ya no hace
# falta el flag --web. Si alguna vez quieres probar la app como ventana de
# escritorio, cambia view a ft.AppView.FLET_APP.

import flet as ft
import webbrowser

# Evita que Flet abra el navegador automáticamente al iniciar.
# El servidor web se levanta igual en http://127.0.0.1:8550/;
# tú abres la pestaña manualmente cuando quieras.
webbrowser.open = lambda *args, **kwargs: None

from frontend.home_screen import build_home_screen
from frontend.theme import FONT_UI

# Las fuentes se registran aquí (una entrada por archivo .ttf). La ruta es
# RELATIVA dentro de la carpeta assets/ del proyecto: Flet la sirve en el
# navegador como /fonts/inter/Inter-Regular.ttf.
#
# Flutter no empareja bien los pesos cuando todos comparten el mismo nombre de
# familia, así que cada peso se registra con su propio nombre ("Inter Bold",
# "JetBrains Mono Medium", ...). home_screen.py usa esos mismos nombres.
FONTS = {
    "Inter Regular": "fonts/inter/Inter-Regular.ttf",
    "Inter Medium": "fonts/inter/Inter-Medium.ttf",
    "Inter SemiBold": "fonts/inter/Inter-SemiBold.ttf",
    "Inter Bold": "fonts/inter/Inter-Bold.ttf",
    "Inter ExtraBold": "fonts/inter/Inter-ExtraBold.ttf",
    "JetBrains Mono Regular": "fonts/jetbrains-mono/JetBrainsMono-Regular.ttf",
    "JetBrains Mono Medium": "fonts/jetbrains-mono/JetBrainsMono-Medium.ttf",
    "JetBrains Mono Bold": "fonts/jetbrains-mono/JetBrainsMono-Bold.ttf",
}


def main(page: ft.Page) -> None:
    page.padding = 0            # el control de márgenes lo hace la propia UI
    page.fonts = FONTS          # fuentes descargadas en assets/fonts/
    page.theme = ft.Theme(font_family=FONT_UI)  # fuente base de toda la app
    page.title = "Tech Store — Precision Hardware"
    build_home_screen(page)


if __name__ == "__main__":
    ft.run(
        main,
        # Abre SIEMPRE en el navegador (nunca en una ventana de escritorio).
        view=ft.AppView.WEB_BROWSER,
        # Puerto fijo y predecible: la app queda en http://127.0.0.1:8550/
        port=8550,
        # Motor de dibujo compatible con cualquier Chrome. El motor por defecto
        # (skwasm) exige requisitos de seguridad que Chrome suele bloquear con
        # extensiones o ajustes de privacidad, y deja la página a medias.
        web_renderer=ft.WebRenderer.CANVAS_KIT,
    )

