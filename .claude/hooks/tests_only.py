"""Hook PreToolUse del tester: solo le deja escribir dentro de split-bill/test/.

Claude Code nos pasa por la entrada estándar un JSON con la herramienta que
se va a usar. Si salimos con código 2, la acción se bloquea y lo que
escribamos en stderr le llega al agente como explicación. Cualquier otro
código distinto de 0 deja pasar la acción, así que ante un error inesperado
hay que salir siempre con 2 (fallar cerrado).
"""

import json
import os
import sys

ALLOWED_DIR = tuple(os.path.normcase(part) for part in ("split-bill", "test"))


def check():
    """Devuelve (permitido, ruta_para_el_mensaje)."""
    data = json.load(sys.stdin)
    path = data["tool_input"]["file_path"]
    if not isinstance(path, str) or not path:
        return False, ""

    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    real_root = os.path.normcase(os.path.realpath(root))
    real_path = os.path.normcase(os.path.realpath(path))
    relative_path = os.path.relpath(real_path, real_root)
    parts = relative_path.split(os.sep)

    # Hace falta estar dentro de la carpeta (al menos un componente más) y no
    # salirse con "..". realpath resuelve enlaces simbólicos antes de comparar.
    allowed = (
        len(parts) > len(ALLOWED_DIR)
        and tuple(parts[: len(ALLOWED_DIR)]) == ALLOWED_DIR
    )
    return allowed, relative_path


try:
    allowed, shown = check()
except Exception as error:  # SystemExit no hereda de Exception: no se captura.
    print(
        f"Bloqueado por el hook: error inesperado al comprobar la ruta "
        f"({type(error).__name__}). Por seguridad se bloquea la escritura.",
        file=sys.stderr,
    )
    sys.exit(2)

if not allowed:
    print(
        f"Bloqueado por el hook: el tester solo puede escribir dentro de split-bill/test/ "
        f"y ha intentado escribir en {shown or 'una ruta vacía o no válida'}. "
        f"Explica el fallo en vez de arreglarlo.",
        file=sys.stderr,
    )
    sys.exit(2)

sys.exit(0)
