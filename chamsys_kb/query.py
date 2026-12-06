"""Query understanding: Spanish->English glossary, product detection, change-notes intent."""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

STOP_EN = set(
    "a an the of to in on for and or is are how do does can i my with what which when where why it this "
    "that be as at by from create make use using set up add want need get new into onto than then so "
    "some any me we you your our".split()
)
STOP_ES = set(
    "de la el los las un una unos unas en con para por que como cual cuales del al y o u se mi mis su sus "
    "es son hay puedo puede hacer hago hace uso usar usa quiero necesito ya ahora no si lo le les me te "
    "nos otro otra otros otras desde hasta sobre entre muy mas menos donde cuando porque pero tambien "
    "este esta esto estos estas ese esa eso modo valores".split()
)

# Spanish (accent-stripped) -> English terms used by the docs.
GLOSSARY = {
    "parchear": "patch", "parcheo": "patch", "parchea": "patch", "parchar": "patch", "parcheado": "patch",
    "foco": "fixture", "focos": "fixture", "luminaria": "fixture", "luminarias": "fixture",
    "aparato": "fixture", "aparatos": "fixture", "cabeza": "head", "cabezas": "head",
    "moviles": "moving", "movil": "moving", "luz": "", "luces": "",
    "paleta": "palette", "paletas": "palette",
    "grabar": "record", "graba": "record", "grabo": "record", "grabado": "record", "grabada": "record",
    "borrar": "delete", "eliminar": "delete", "elimina": "delete", "borra": "delete",
    "resetear": "reset", "restablecer": "reset", "reiniciar": "reset", "restablece": "reset",
    "fabrica": "factory", "fundido": "fade", "fundidos": "fade", "tiempos": "time", "tiempo": "time",
    "escena": "scene", "escenas": "scene", "efecto": "effect", "efectos": "effect",
    "consola": "console", "consolas": "console",
    "actualizar": "upgrade", "actualizacion": "upgrade", "actualiza": "upgrade", "actualizo": "upgrade",
    "licencia": "licence", "licencias": "licence", "instalar": "install", "instalacion": "install",
    "instala": "install", "conectar": "connect", "conexion": "connection", "conecta": "connect",
    "respaldo": "backup", "grupo": "group", "grupos": "group", "agrupar": "group",
    "editar": "edit", "edita": "edit", "editor": "editor", "teclado": "keyboard", "atajos": "shortcuts",
    "atajo": "shortcut", "configurar": "", "configuracion": "configuration", "ajustes": "settings",
    "ajustar": "settings", "salida": "output", "salidas": "output", "entrada": "input", "entradas": "input",
    "remoto": "remote", "remota": "remote", "controlar": "control", "red": "network", "nodo": "node",
    "nodos": "node", "cambiar": "change", "cambios": "change", "cambio": "change",
    "sincronizar": "timecode", "sincronizacion": "timecode", "disparar": "trigger", "dispara": "trigger",
    "copia": "backup", "copiar": "copy", "mover": "move", "pantalla": "window", "ventana": "window",
    "cola": "stack", "reproduccion": "playback", "reproducir": "play", "sonido": "audio", "musica": "audio",
    "problema": "troubleshooting", "problemas": "troubleshooting", "error": "troubleshooting",
    "novedades": "change", "versiones": "version", "version": "version",
    "universo": "universe", "universos": "universe", "mapa": "map", "pixeles": "pixel",
    "mezcla": "mix", "mezclar": "mix", "color": "colour", "colores": "colour",
    "intensidad": "intensity", "posicion": "position", "gobo": "gobo", "velocidad": "speed",
    "arranque": "start", "iniciar": "start", "parar": "stop", "detener": "stop",
}

# product keyword -> component slug (checked on the raw lowercase query)
PRODUCTS = [
    (r"\bmq[\s-]*stadium[\s-]*console\b", "mq-stadium-console-qs"),
    (r"\bmq[\s-]*stadium[\s-]*connect\b", "mq-stadium-connect-qs"),
    (r"\bmq[\s-]*compact\b|\bcompact[\s-]*console\b", "mq-compact-console-qs"),
    (r"\bquick[\s-]?q\b", "quickq"),
    (r"\bmagic[\s-]?hd\b", "magichd"),
    (r"\bmagic[\s-]?vis\b", "magicvis"),
    (r"\bmagic[\s-]?q\b", "magicq"),
    (r"\bgenetix\b", "genetix"),
    (r"\bmedia[\s-]?master\b", "mediamaster"),
    (r"\bsnake[\s-]?sys\b", "snakesys"),
    (r"\btouch[\s-]?scene\b", "touchscene"),
]
PRODUCT_WORDS = {"magicq", "magic", "quickq", "quick", "genetix", "mediamaster", "media", "master", "magichd",
                 "magicvis", "snakesys", "touchscene", "mq", "stadium", "compact", "console", "connect"}

# multi-word Spanish expressions -> English
PHRASES = [
    (r"(dos|2|varias|multiples|otra) consolas?", "multi console"),
    (r"modo backup|consola de respaldo", "multi console backup"),
    (r"atajos de teclado", "shortcuts keyboard"),
    (r"valores de fabrica", "factory reset"),
    (r"luces moviles|cabezas moviles", "moving head"),
    (r"control remoto", "remote control"),
]
META_CHANGE = {"release", "releases", "notes", "note", "change", "changes", "changelog", "new", "version",
               "latest", "changed", "whats", "what", "last", "recent", "ultima", "nueva", "nuevo"}

CHANGE_RE = re.compile(
    r"release notes|change[\s-]?notes|changelog|what'?s new|what is new|what changed|novedades|"
    r"que ha cambiado|que cambia|nuevo en|cambios en la version|notas de (la )?version"
)
VERSION3_RE = re.compile(r"\b(\d+)\.(\d+)\.(\d+)\b")
VERSION1_RE = re.compile(r"\bversi[oó]n\s*(\d{1,2})\b|\bversion\s*(\d{1,2})\b|\bv(\d{1,2})\b")


def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


@dataclass
class Analysis:
    tokens: list[str]
    component: str | None = None
    url_like: str | None = None
    change_intent: bool = False
    notes: list[str] = field(default_factory=list)


def analyze(query: str, component: str | None = None) -> Analysis:
    raw = strip_accents(query.lower())
    a = Analysis(tokens=[], component=component)

    a.change_intent = bool(CHANGE_RE.search(raw))
    inferred = None
    for pat, comp in PRODUCTS:
        if re.search(pat, raw):
            inferred = comp
            break

    if a.change_intent:
        product = inferred if inferred in ("quickq", "mediamaster", "magicq") else "magicq"
        if product == "quickq" and re.search(r"\bremote\b|\bremoto\b|\bapp\b", raw):
            product = "quickq-remote"
        a.component = a.component or f"{product}-change-notes"
        m3 = VERSION3_RE.search(raw)
        m1 = VERSION1_RE.search(raw)
        if m3 and product == "magicq":
            a.url_like = f"%version{m3.group(1)}-{m3.group(2)}-{m3.group(3)}%"
        elif m1 and product == "quickq":
            n = int(next(g for g in m1.groups() if g))
            a.url_like = f"%version{n:03d}%"
    elif inferred and not a.component:
        a.component = inferred

    for pat, rep in PHRASES:
        raw = re.sub(pat, rep, raw)
    words = re.findall(r"[\w][\w\-\.]*", raw)
    out: list[str] = []
    for w in words:
        w = w.strip(".-")
        if not w or w in STOP_EN or w in STOP_ES:
            continue
        if w in GLOSSARY:
            w = GLOSSARY[w]
            if not w:
                continue
        if a.change_intent and w in META_CHANGE:
            continue
        if (inferred and w in PRODUCT_WORDS) and len(words) > 2:
            continue
        if VERSION3_RE.fullmatch(w) and a.change_intent:
            continue
        out.append(w)
    a.tokens = out if (out or a.change_intent) else [w for w in words if w]
    return a
