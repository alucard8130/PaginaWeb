"""Centro de ayuda: productos y guías publicadas. El contenido de cada guía vive en guias/<archivo>.html."""
import os, re
from markupsafe import Markup

BASE = os.path.join(os.path.dirname(__file__), "guias")

PRODUCTOS = {
    "campus": {
        "nombre": "GESAC Campus",
        "descripcion": "ERP para escuelas: alumnos, cobros, gastos, presupuestos y nómina en un solo lugar.",
        "guias": [
            {
                "slug": "manual",
                "archivo": "campus_manual.html",
                "titulo": "Manual de usuario de GESAC Campus",
                "titulo_seo": "Manual de usuario GESAC Campus — Guía paso a paso para tu escuela",
                "descripcion": "Guía paso a paso de GESAC Campus: dashboard, alumnos y cartera vencida, importación de ingresos, admisiones, gastos, tesorería, presupuestos, estado de resultados y nómina.",
            },
        ],
    },
}


def guia(producto, slug):
    p = PRODUCTOS.get(producto)
    if not p:
        return None, None
    for g in p["guias"]:
        if g["slug"] == slug:
            return p, g
    return p, None


def contenido(g):
    """Devuelve (html, índice) de una guía; el índice se arma con sus encabezados h2."""
    with open(os.path.join(BASE, g["archivo"]), encoding="utf-8") as f:
        html = f.read()
    toc = [(m.group(1), re.sub(r"<[^>]+>", "", m.group(2))) for m in re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>', html)]
    return Markup(html), toc
