# Respaldo (backup) de la base de datos de Tech Store.
#
# Crea una copia de seguridad de database/techstore.db en
# ~/Documents/TechStoreBackups/ con un nombre basado en la fecha y hora,
# abre el original en SOLO LECTURA (no puede modificarlo) y comprueba con
# PRAGMA integrity_check que la copia no esté corrupta.
#
# Uso (desde la raíz del proyecto):
#   .venv/bin/python database/respaldo_bd.py

import sqlite3

from contextlib import closing
from datetime import datetime
from pathlib import Path

# La BD real del proyecto se llama techstore.db (no tech_store.sqlite3).
raiz = Path(__file__).resolve().parent
original = raiz / "techstore.db"

if not original.exists():
    raise SystemExit(
        f"No existe la base de datos: {original}\n"
        "Arranca la app al menos una vez (python main.py) para que se cree."
    )

carpeta = Path.home() / "Documents" / "TechStoreBackups"
carpeta.mkdir(parents=True, exist_ok=True)

fecha = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
destino = carpeta / f"techstore_{fecha}.db"

# mode=ro: el original se abre en solo lectura; el respaldo no puede tocarlo.
with closing(sqlite3.connect(
    original.as_uri() + "?mode=ro", uri=True
)) as origen:

    with closing(sqlite3.connect(destino)) as copia:
        origen.backup(copia)

        resultado = copia.execute(
            "PRAGMA integrity_check"
        ).fetchall()

        if resultado != [("ok",)]:
            raise RuntimeError("El respaldo no superó la comprobación")

print(f"Backup creado: {destino}")