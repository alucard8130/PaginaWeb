"""Encuesta de uso de GESAC Condominios: preguntas, validación, guardado y resumen."""
import json
import re

MODULOS = [
    ("cobros", "Cobros y cartera"),
    ("cobranza", "Cobranza (morosos)"),
    ("facturacion", "Facturación"),
    ("estados_cuenta", "Estados de cuenta"),
    ("reportes", "Reportes financieros"),
    ("gastos", "Gastos y presupuestos"),
    ("checador", "Reloj checador"),
    ("otro", "Otro"),
]
FRECUENCIA = [
    ("diario", "A diario"),
    ("varias_semana", "Varias veces por semana"),
    ("semanal", "Una vez por semana"),
    ("mensual", "Una vez al mes o menos"),
]
AHORRO = [
    ("nada", "Nada"),
    ("poco", "Poco"),
    ("bastante", "Bastante"),
    ("mucho", "Mucho"),
]
_MOD = dict(MODULOS)
_FREC = dict(FRECUENCIA)
_AHO = dict(AHORRO)

PREGUNTAS_CSV = [
    ("frecuencia", "Frecuencia de uso"),
    ("usos", "Para qué lo usa"),
    ("mas_util", "Módulo más útil"),
    ("mas_dificil", "Módulo más difícil"),
    ("ahorro", "Tiempo que ahorra"),
    ("falta", "Qué le falta"),
    ("contactar", "Acepta contacto"),
    ("telefono", "Teléfono"),
]


def _txt(valor, maximo):
    return re.sub(r"\s+", " ", str(valor or "")).strip()[:maximo]


def validar(datos):
    """Devuelve (respuesta limpia, error). Solo acepta los valores del formulario."""
    frecuencia = datos.get("frecuencia")
    ahorro = datos.get("ahorro")
    usos = datos.get("usos") or []
    if isinstance(usos, str):
        usos = [usos]
    usos = [u for u in usos if u in _MOD]
    mas_util = datos.get("mas_util") or ""
    mas_dificil = datos.get("mas_dificil") or ""
    if frecuencia not in _FREC or ahorro not in _AHO or not usos:
        return None, "Contesta al menos la frecuencia, para qué lo usas y cuánto tiempo te ahorra."
    if mas_util not in _MOD and mas_util != "ninguno":
        mas_util = ""
    if mas_dificil not in _MOD and mas_dificil != "ninguno":
        mas_dificil = ""
    contactar = datos.get("contactar") in (True, "si", "sí", "1", "true", "on")
    telefono = re.sub(r"[^\d+ ()-]", "", str(datos.get("telefono") or ""))[:25]
    return {
        "frecuencia": frecuencia,
        "usos": usos,
        "mas_util": mas_util,
        "mas_dificil": mas_dificil,
        "ahorro": ahorro,
        "falta": _txt(datos.get("falta"), 1500),
        "contactar": contactar,
        "telefono": telefono if contactar else "",
    }, None


def etiqueta(clave, tabla):
    return {"ninguno": "Ninguno"}.get(clave) or dict(tabla).get(clave, clave or "")


def texto_correo(empresa, nombre, r):
    usos = ", ".join(etiqueta(u, MODULOS) for u in r["usos"])
    lineas = [
        "Nueva respuesta a la encuesta de uso de GESAC Condominios",
        "",
        f"Empresa: {empresa or '(no indicada)'}",
        f"Nombre: {nombre or '(no indicado)'}",
        "",
        f"Frecuencia de uso: {etiqueta(r['frecuencia'], FRECUENCIA)}",
        f"Lo usa para: {usos}",
        f"Módulo más útil: {etiqueta(r['mas_util'], MODULOS) or '-'}",
        f"Módulo más difícil: {etiqueta(r['mas_dificil'], MODULOS) or '-'}",
        f"Tiempo que le ahorra: {etiqueta(r['ahorro'], AHORRO)}",
        f"Lo que le falta: {r['falta'] or '-'}",
        f"Acepta que lo contacten: {'Sí' if r['contactar'] else 'No'}" + (f" ({r['telefono']})" if r["telefono"] else ""),
    ]
    return "\n".join(lineas) + "\n"


# ------------------------------------------------------------------ base de datos
SQL_TABLA = """
CREATE TABLE IF NOT EXISTS encuesta_uso (
    id SERIAL PRIMARY KEY,
    creada TIMESTAMPTZ NOT NULL DEFAULT now(),
    empresa TEXT NOT NULL DEFAULT '',
    nombre TEXT NOT NULL DEFAULT '',
    respuesta JSONB NOT NULL
)
"""


def guardar(conexion, empresa, nombre, respuesta):
    """Inserta la respuesta con una conexión psycopg ya abierta (crea la tabla si falta)."""
    with conexion:
        with conexion.cursor() as cur:
            cur.execute(SQL_TABLA)
            cur.execute(
                "INSERT INTO encuesta_uso (empresa, nombre, respuesta) VALUES (%s, %s, %s)",
                (empresa, nombre, json.dumps(respuesta, ensure_ascii=False)),
            )


def leer(conexion):
    with conexion:
        with conexion.cursor() as cur:
            cur.execute(SQL_TABLA)
            cur.execute("SELECT id, creada, empresa, nombre, respuesta FROM encuesta_uso ORDER BY id DESC")
            return cur.fetchall()


def resumen(filas):
    """Conteos por pregunta a partir de filas (dicts con 'respuesta')."""
    n = len(filas)

    def cuenta(campo, tabla, multiple=False):
        c = {}
        for f in filas:
            v = f["respuesta"].get(campo)
            for x in (v if multiple else [v]):
                if x:
                    c[x] = c.get(x, 0) + 1
        return [(etiqueta(k, tabla), c[k], round(100 * c[k] / n) if n else 0) for k in sorted(c, key=lambda k: -c[k])]

    return {
        "total": n,
        "frecuencia": cuenta("frecuencia", FRECUENCIA),
        "usos": cuenta("usos", MODULOS, multiple=True),
        "mas_util": cuenta("mas_util", MODULOS),
        "mas_dificil": cuenta("mas_dificil", MODULOS),
        "ahorro": cuenta("ahorro", AHORRO),
        "contactar": sum(1 for f in filas if f["respuesta"].get("contactar")),
    }
