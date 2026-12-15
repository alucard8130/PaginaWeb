"""Metadatos de posicionamiento (SEO) y vista previa al compartir, por ruta."""
import os

SITE_URL = os.getenv("SITE_URL", "https://www.devsoftheron.com.mx").rstrip("/")
IMAGEN_GESAC = "/static/imagenes/dashboard_inicial.png"
IMAGEN_MARCA = "/static/imagenes/iconoGESAC.png"

PAGINAS = {
    "/": {
        "titulo": "Innovación & Tecnología — SoftHeron",
        "descripcion": "SoftHeron desarrolla sistemas web a la medida y ERP GESAC para condominios, escuelas, arrendamiento y gimnasios. No pagas hasta que funcione en producción.",
        "imagen": IMAGEN_MARCA,
    },
    "/gestor_administrativo": {
        "titulo": "GESAC Condominios — Sistema administrativo condominal",
        "descripcion": "GESAC Condominios: cobranza, facturación CFDI, pagos en línea, reportes financieros, reloj checador y portal del empleado. Prueba gratis 30 días, propiedades ilimitadas.",
        "imagen": IMAGEN_GESAC,
    },
    "/gesac_campus": {
        "titulo": "GESAC Campus — ERP para instituciones educativas",
        "descripcion": "GESAC Campus: ERP para escuelas con admisiones, alumnos, gastos, presupuestos y nómina en un solo lugar.",
        "imagen": IMAGEN_MARCA,
    },
    "/gesac_leasing": {
        "titulo": "GESAC Leasing — Administración de arrendamientos",
        "descripcion": "GESAC Leasing: administración de arrendamientos y subarrendamientos con contratos, calendario de rentas e incrementos por INPC.",
        "imagen": IMAGEN_MARCA,
    },
    "/gymfacil": {
        "titulo": "GymFácil — Sistema para administrar gimnasios",
        "descripcion": "GymFácil: sistema para administrar gimnasios en México. Socios, membresías, cobros, check-in con QR y página web propia. 10 días gratis.",
        "imagen": IMAGEN_MARCA,
    },
    "/marketing_digital_ia": {
        "titulo": "Marketing digital con IA — Página web y redes sociales | SoftHeron",
        "descripcion": "Marketing digital con inteligencia artificial: página web, calendario de contenido y publicaciones para Facebook, Instagram y TikTok, revisadas por una persona.",
        "imagen": IMAGEN_MARCA,
    },
    "/ayuda": {
        "titulo": "Centro de ayuda GESAC — Capacitación, videos y guías",
        "descripcion": "Centro de ayuda de GESAC: videos de capacitación y guías paso a paso para condominios, escuelas, arrendamientos y reloj checador.",
        "imagen": IMAGEN_MARCA,
    },
    "/ayuda/checa": {
        "titulo": "Capacitación GESAC Checa — Videos guiados para empleados y administradores",
        "descripcion": "Aprende a marcar tu asistencia con GESAC Checa: desde el celular, con huella o Face ID y en el kiosco con PIN. Y para administradores: configura turnos, kiosco y reportes. Videos guiados con voz.",
        "imagen": IMAGEN_MARCA,
    },
    "/encuesta": {
        "titulo": "Encuesta de uso — GESAC Condominios",
        "descripcion": "Cuéntanos cómo usas GESAC Condominios. Te toma 2 minutos y nos ayuda a mejorarlo.",
        "imagen": IMAGEN_MARCA,
    },
    "/mantpro_app": {
        "titulo": "MantPro — Gestión de mantenimiento",
        "descripcion": "MantPro: gestión de mantenimiento con reportes, presupuestos, almacén y análisis de rentabilidad. Bilingüe español e inglés.",
        "imagen": IMAGEN_MARCA,
    },
    "/descargas": {
        "titulo": "Descarga de aplicaciones — SoftHeron",
        "descripcion": "Descarga las aplicaciones de SoftHeron: GESAC Condominios y MantPro.",
        "imagen": IMAGEN_MARCA,
    },
    "/beta": {
        "titulo": "Programa de beta testers — SoftHeron",
        "descripcion": "Programa de beta testers de SoftHeron en Google Play: prueba las apps antes que nadie.",
        "imagen": IMAGEN_MARCA,
    },
    "/novedades": {
        "titulo": "Novedades de GESAC",
        "descripcion": "Novedades de GESAC: portal del empleado, reloj checador alineado a la reforma de jornada 2026–2030, vacaciones con validación de saldo y más.",
        "imagen": IMAGEN_GESAC,
    },
    "/politica_privacidad_gesac_condominos": {
        "titulo": "Política de privacidad — GESAC Condominios",
        "descripcion": "Política de privacidad de GESAC Condominios: datos que recopilamos, uso, seguridad, derechos ARCO y tratamiento de datos de empleados.",
        "imagen": IMAGEN_MARCA,
    },
}

# Páginas que se listan en sitemap.xml (en orden de importancia)
SITEMAP = ["/", "/gestor_administrativo", "/novedades", "/gesac_campus", "/gesac_leasing", "/gymfacil", "/marketing_digital_ia",
           "/ayuda", "/ayuda/checa", "/mantpro_app", "/descargas", "/beta", "/politica_privacidad_gesac_condominos"]


# Centro de ayuda: cada producto y cada guía publicada en guias.py entra sola a PAGINAS y al sitemap
from guias import PRODUCTOS  # noqa: E402

for _clave, _p in PRODUCTOS.items():
    PAGINAS[f"/ayuda/{_clave}"] = {
        "titulo": f"Ayuda {_p['nombre']} — Guías y manuales",
        "descripcion": f"Guías y manuales de {_p['nombre']}. {_p['descripcion']}",
        "imagen": IMAGEN_MARCA,
    }
    SITEMAP.append(f"/ayuda/{_clave}")
    for _g in _p["guias"]:
        PAGINAS[f"/ayuda/{_clave}/{_g['slug']}"] = {
            "titulo": _g["titulo_seo"],
            "descripcion": _g["descripcion"],
            "imagen": IMAGEN_MARCA,
        }
        SITEMAP.append(f"/ayuda/{_clave}/{_g['slug']}")
