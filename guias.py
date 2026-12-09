"""Centro de ayuda: productos y guías publicadas. El contenido de cada guía vive en guias/<archivo>.html."""
import os, re
from markupsafe import Markup

BASE = os.path.join(os.path.dirname(__file__), "guias")

PRODUCTOS = {
    "condominios": {
        "nombre": "GESAC Condominios",
        "descripcion": "Cobranza, facturación y pagos en línea para plazas comerciales y condominios habitacionales.",
        "guias": [
            {
                "slug": "cobros-automaticos",
                "archivo": "condominios_cobros_automaticos.html",
                "titulo": "Cobros automáticos por estado de cuenta bancario",
                "titulo_seo": "Cobros automáticos con IA por estado de cuenta bancario — GESAC Condominios",
                "descripcion": "Cómo identificar y asignar los pagos de tus clientes automáticamente subiendo el estado de cuenta de tu banco. Plan Premium.",
            },
            {
                "slug": "gestion-cobranza",
                "archivo": "condominios_gestion_cobranza.html",
                "titulo": "Gestión de cobranza: expedientes, plan de pago y carta extrajudicial",
                "titulo_seo": "Gestión de cobranza de cuotas vencidas, paso a paso — GESAC Condominios",
                "descripcion": "Guía completa del módulo de cobranza con un caso de principio a fin: expedientes, etapas, bitácora, plantillas de correo, carta extrajudicial y plan de pago.",
            },
            {
                "slug": "habitacional",
                "archivo": "condominios_habitacional.html",
                "titulo": "GESAC para condominios habitacionales",
                "titulo_seo": "Software para condominios habitacionales: viviendas, cuotas y facturación — GESAC",
                "descripcion": "Guía de uso para condominios residenciales: alta de viviendas, cuotas de mantenimiento, facturación, cobros, cartera vencida y portal para residentes.",
            },
            {
                "slug": "estacionamiento",
                "archivo": "condominios_estacionamiento.html",
                "titulo": "Ingresos por estacionamiento",
                "titulo_seo": "Control de ingresos por estacionamiento: cortes, tickets y facturas — GESAC",
                "descripcion": "Cómo registrar los cortes de tu estacionamiento, importar tickets desde CSV y generar la factura, ya sea plaza propia u operador externo con renta fija.",
            },
            {
                "slug": "arrendamiento-areas-comunes",
                "archivo": "condominios_arrendamientos.html",
                "titulo": "Arrendamiento de áreas comunes y contratos",
                "titulo_seo": "Contratos de arrendamiento de áreas comunes: renovación y facturación automática — GESAC",
                "descripcion": "Cómo administrar el arrendamiento de las áreas comunes de tu propiedad: inventario de áreas, contratos, renovaciones, renta variable y facturación automática.",
            },
        ],
    },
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
