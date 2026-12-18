"""Hook PreToolUse del docs-writer: solo le deja escribir archivos .md fuera de .claude/
y que no sean CLAUDE*.md (se cargan como instrucciones en todas las sesiones).

Claude Code nos pasa por la entrada estándar un JSON con la herramienta que
se va a usar. Si salimos con código 2, la acción se bloquea y lo que
escribamos en stderr le llega al agente como explicación. Cualquier otro
código distinto de 0 deja pasar la acción, así que ante un error inesperado
hay que salir siempre con 2 (fallar cerrado).
"""

import json
import os
import sys

EXTENSION = ".md"
FORBIDDEN_DIR = ".claude"  # se compara en minúsculas: en macOS ".Claude" es la misma carpeta
FORBIDDEN_PREFIX = "claude"  # CLAUDE.md, CLAUDE.local.md... (en minúsculas, en cualquier carpeta)


def check():
    """Devuelve (permitido, ruta_para_el_mensaje)."""
    data = json.load(sys.stdin)
    path = data["tool_input"]["file_path"]
    if not isinstance(path, str) or not path:
        return False, ""

    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    real_root = os.path.normcase(os.path.realpath(root))
    # Una ruta relativa se interpreta desde la raíz del proyecto.
    real_path = os.path.normcase(os.path.realpath(os.path.join(real_root, path)))
    relative_path = os.path.relpath(real_path, real_root)
    parts = relative_path.split(os.sep)

    # Dentro de la raíz (sin salirse con ".."), con extensión .md y fuera de
    # .claude/ y que no sea CLAUDE*.md. realpath resuelve enlaces simbólicos antes de comparar, así que
    # un enlace que salga del repo o entre en .claude/ se detecta aquí.
    inside_root = parts[0] != os.pardir and relative_path != os.curdir
    is_markdown = os.path.splitext(real_path)[1].lower() == EXTENSION
    in_claude_dir = parts[0].lower() == FORBIDDEN_DIR
    # El nombre se toma de la ruta real: un enlace notes.md -> CLAUDE.md se bloquea.
    is_instructions = os.path.basename(real_path).lower().startswith(FORBIDDEN_PREFIX)
    allowed = inside_root and is_markdown and not in_claude_dir and not is_instructions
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
        f"Bloqueado por el hook: el docs-writer solo puede escribir archivos .md "
        f"dentro del proyecto, fuera de .claude/ y sin tocar CLAUDE*.md, y ha intentado escribir en "
        f"{shown or 'una ruta vacía o no válida'}. "
        f"Si hace falta cambiar otra cosa, pídelo en tu respuesta.",
        file=sys.stderr,
    )
    sys.exit(2)

sys.exit(0)
