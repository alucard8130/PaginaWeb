
import os
import re
import time
from datetime import datetime
from functools import wraps
from urllib.parse import quote

from dotenv import load_dotenv
from flask import (
    Flask,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from flask_mail import Mail, Message
from psycopg import connect
from psycopg.rows import dict_row

import encuesta as enc
from guias import PRODUCTOS, contenido, guia
from novedades import NOVEDADES
from seo import IMAGEN_MARCA, PAGINAS, SITE_URL, SITEMAP

load_dotenv()


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")


# Ruta para servir ads.txt desde la raíz
@app.route("/ads.txt")
def ads_txt():
    return send_from_directory(".", "ads.txt")


app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER", "smtp.live.com")
app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", 587))  # noqa: PLW1508
app.config["MAIL_USE_TLS"] = os.getenv("MAIL_USE_TLS", "true").lower() == "true"
app.config["MAIL_USE_SSL"] = os.getenv("MAIL_USE_SSL", "false").lower() == "true"
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_DEFAULT_SENDER")

mail = Mail(app)


# Cambia esta contraseña por una segura
ADMIN_PASSWORD =os.getenv("ADMIN_PASSWORD")
#app.secret_key = 'una_clave_secreta_larga_y_aleatoria'  # si no tienes ya una

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged'):
            return redirect(url_for('admin_login', next=request.path))
        return f(*args, **kwargs)
    return decorated

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['admin_logged'] = True
            return redirect(request.args.get('next') or '/admin/testimonios')
        error = 'Contraseña incorrecta'
    return render_template('admin_login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged', None)
    return redirect('/admin/login')





@app.route("/")
def tec():
    return render_template("index.html")


# ---------------------------------------------------------------- novedades
@app.context_processor
def inyectar_novedades():
    """Disponibles en todas las plantillas: la última novedad (para la barra de avisos)."""
    return {"ultima_novedad": NOVEDADES[0] if NOVEDADES else None}


@app.context_processor
def inyectar_seo():
    """Metadatos SEO de la página actual y el ID opcional de Google Analytics 4 (variable GA_MEASUREMENT_ID)."""
    meta = PAGINAS.get(request.path)
    seo = None
    if meta:
        seo = {
            "descripcion": meta["descripcion"],
            "url": SITE_URL + ("" if request.path == "/" else request.path),
            "imagen": SITE_URL + meta.get("imagen", IMAGEN_MARCA),
            "titulo": meta["titulo"],
        }
    return {"seo": seo, "ga_id": os.getenv("GA_MEASUREMENT_ID", "").strip() or None}


@app.route("/robots.txt")
def robots():
    cuerpo = f"User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /contacto\nDisallow: /encuesta\n\nSitemap: {SITE_URL}/sitemap.xml\n"
    return app.response_class(cuerpo, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    filas = "".join(
        f"  <url><loc>{SITE_URL}{'' if ruta == '/' else ruta}</loc></url>\n" for ruta in SITEMAP
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{filas}</urlset>\n'
    return app.response_class(xml, mimetype="application/xml")


@app.route("/novedades")
def novedades():
    return render_template("novedades.html", novedades=NOVEDADES)


# ---------------------------------------------------------------- contacto
CONTACTO_DESTINO = os.getenv("CONTACT_TO", "adminsoftheron@gesacadmin.com")
WHATSAPP_NUMERO = "525548822343"
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_envios_por_ip = {}   # ip -> [timestamps]; en memoria, suficiente para frenar spam básico
LIMITE_ENVIOS = 5     # por IP y por hora


def _limpia(valor, maximo):
    """Texto de una línea sin saltos (evita inyección en encabezados del correo)."""
    return re.sub(r"[\r\n\t]+", " ", str(valor or "")).strip()[:maximo]


def _excede_limite(ip):
    ahora = time.time()
    recientes = [t for t in _envios_por_ip.get(ip, []) if ahora - t < 3600]
    if len(recientes) >= LIMITE_ENVIOS:
        _envios_por_ip[ip] = recientes
        return True
    recientes.append(ahora)
    _envios_por_ip[ip] = recientes
    return False


@app.route("/contacto", methods=["POST"])
def contacto():
    datos = request.get_json(silent=True) or request.form
    # Campo trampa: los bots lo llenan, las personas no lo ven. Se responde "ok" sin enviar nada.
    if datos.get("sitio_web"):
        return jsonify(ok=True)

    nombre = _limpia(datos.get("nombre"), 120)
    correo = _limpia(datos.get("correo"), 150)
    telefono = _limpia(datos.get("telefono"), 30)
    mensaje = str(datos.get("mensaje") or "").strip()[:3000]

    if not nombre or not mensaje or not _EMAIL_RE.match(correo):
        return jsonify(ok=False, error="Escribe tu nombre, un correo válido y tu mensaje."), 400

    ip = (request.headers.get("X-Forwarded-For", request.remote_addr or "") or "").split(",")[0].strip()
    if _excede_limite(ip):
        return jsonify(ok=False, error="Has enviado varios mensajes seguidos. Intenta más tarde o escríbenos por WhatsApp."), 429

    texto_wa = f"Hola, soy {nombre}. Te escribí desde la página: {mensaje[:300]}"
    wa_url = f"https://wa.me/{WHATSAPP_NUMERO}?text={quote(texto_wa)}"

    cuerpo = f"Nuevo mensaje desde la página de SoftHeron\n\nNombre: {nombre}\nCorreo: {correo}\nTeléfono/WhatsApp: {telefono or '(no indicado)'}\n\nMensaje:\n{mensaje}\n"
    solo_digitos = re.sub(r"\D", "", telefono)
    if len(solo_digitos) >= 10:
        numero = solo_digitos if len(solo_digitos) > 10 else "52" + solo_digitos
        cuerpo += f"\nResponder por WhatsApp: https://wa.me/{numero}\n"

    enviado = False
    try:
        msg = Message(subject=f"[Página SoftHeron] Mensaje de {nombre}", recipients=[CONTACTO_DESTINO], reply_to=correo, body=cuerpo)
        mail.send(msg)
        enviado = True
    except Exception:  # noqa: BLE001
        app.logger.exception("No se pudo enviar el correo de contacto")

    # Siempre queda en el log de la aplicación, para no perder el prospecto si falla el correo.
    app.logger.info("CONTACTO web: %s | %s | %s | %s", nombre, correo, telefono, mensaje[:200].replace("\n", " "))

    if not enviado:
        return jsonify(ok=False, error="No pudimos enviar tu mensaje por correo. Escríbenos por WhatsApp, por favor.", wa_url=wa_url), 502
    return jsonify(ok=True, wa_url=wa_url)




# ---------------------------------------------------------------- encuesta de uso (GESAC Condominios)
_encuestas_por_ip = {}   # ip -> [timestamps]; en memoria
LIMITE_ENCUESTAS = 15    # por IP y por hora (una oficina comparte IP)


def _conexion_db():
    """Conexión a Postgres si existe DATABASE_URL; si no, None (la encuesta llega solo por correo y log)."""
    if not DATABASE_URL:
        return None
    return connect(DATABASE_URL, row_factory=dict_row)


@app.route("/encuesta", methods=["GET", "POST"])
def encuesta():
    if request.method == "GET":
        return render_template(
            "encuesta.html",
            empresa=_limpia(request.args.get("empresa"), 120),
            modulos=enc.MODULOS, frecuencia=enc.FRECUENCIA, ahorro=enc.AHORRO,
            wa_url=f"https://wa.me/{WHATSAPP_NUMERO}?text={quote('Hola, tengo una duda sobre la encuesta de GESAC')}",
        )

    datos = request.get_json(silent=True) or {}
    if datos.get("sitio_web"):   # campo trampa para bots
        return jsonify(ok=True)
    ip = (request.headers.get("X-Forwarded-For", request.remote_addr or "") or "").split(",")[0].strip()
    ahora = time.time()
    recientes = [t for t in _encuestas_por_ip.get(ip, []) if ahora - t < 3600]
    if len(recientes) >= LIMITE_ENCUESTAS:
        _encuestas_por_ip[ip] = recientes
        return jsonify(ok=False, error="Se enviaron muchas respuestas desde esta red. Intenta más tarde."), 429

    respuesta, error = enc.validar(datos)
    if error:
        return jsonify(ok=False, error=error), 400
    empresa = _limpia(datos.get("empresa"), 120)
    nombre = _limpia(datos.get("nombre"), 120)

    guardada = False
    try:
        conexion = _conexion_db()
        if conexion is not None:
            try:
                enc.guardar(conexion, empresa, nombre, respuesta)
                guardada = True
            finally:
                conexion.close()
    except Exception:  # noqa: BLE001
        app.logger.exception("No se pudo guardar la encuesta en la base de datos")
    try:
        msg = Message(subject=f"[Encuesta GESAC] {empresa or 'Sin empresa'}", recipients=[CONTACTO_DESTINO],
                      body=enc.texto_correo(empresa, nombre, respuesta))
        mail.send(msg)
        guardada = True
    except Exception:  # noqa: BLE001
        app.logger.exception("No se pudo enviar por correo la encuesta")
    # Siempre queda en el log, para no perder la respuesta si fallan la base y el correo.
    app.logger.info("ENCUESTA uso: %s | %s | %s", empresa, nombre, respuesta)

    if not guardada:
        return jsonify(ok=False, error="No pudimos guardar tu respuesta. Intenta de nuevo en unos minutos."), 502
    recientes.append(ahora)
    _encuestas_por_ip[ip] = recientes
    return jsonify(ok=True)


@app.route("/admin/encuestas")
@login_required
def admin_encuestas():
    filas, aviso = [], None
    try:
        conexion = _conexion_db()
        if conexion is None:
            aviso = "No hay base de datos configurada (DATABASE_URL): las respuestas llegan solo por correo."
        else:
            try:
                filas = enc.leer(conexion)
            finally:
                conexion.close()
    except Exception:  # noqa: BLE001
        app.logger.exception("No se pudieron leer las encuestas")
        aviso = "No se pudo leer la base de datos."
    return render_template("admin_encuestas.html", r=enc.resumen(filas), filas=filas, aviso=aviso, enc=enc)


@app.route("/admin/encuestas.csv")
@login_required
def admin_encuestas_csv():
    import csv
    import io

    conexion = _conexion_db()
    filas = []
    if conexion is not None:
        try:
            filas = enc.leer(conexion)
        finally:
            conexion.close()
    salida = io.StringIO()
    w = csv.writer(salida)
    w.writerow(["Fecha", "Empresa", "Nombre"] + [t for _, t in enc.PREGUNTAS_CSV])
    for f in filas:
        r = f["respuesta"]
        w.writerow([
            f["creada"].strftime("%Y-%m-%d %H:%M"), f["empresa"], f["nombre"],
            enc.etiqueta(r.get("frecuencia"), enc.FRECUENCIA),
            "; ".join(enc.etiqueta(u, enc.MODULOS) for u in r.get("usos", [])),
            enc.etiqueta(r.get("mas_util"), enc.MODULOS), enc.etiqueta(r.get("mas_dificil"), enc.MODULOS),
            enc.etiqueta(r.get("ahorro"), enc.AHORRO), r.get("falta", ""),
            "Sí" if r.get("contactar") else "No", r.get("telefono", ""),
        ])
    return app.response_class("\ufeff" + salida.getvalue(), mimetype="text/csv",
                              headers={"Content-Disposition": "attachment; filename=encuesta_uso_gesac.csv"})



@app.route("/gestor_administrativo")
def gestor_condominal():
    return render_template("gestor_administrativo.html")

#beta testers
@app.route("/beta")
def beta():
    return render_template("beta.html")


#descargas
@app.route("/descargas")
def descargas():
    return render_template("descarga_app.html")

#mantpro
@app.route("/mantpro_app")
def mantpro():
    return render_template("mantpro.html")


# Ruta para política de privacidad GESAC Condóminos
@app.route('/politica_privacidad_gesac_condominos')
def politica():
    return render_template('politica_privacidad_gesac_condominos.html')

@app.route('/gesac_campus')
def gesac_campus():
    return render_template('gesac_campus.html')

@app.route('/ayuda')
def ayuda():
    return render_template('ayuda.html', productos=PRODUCTOS)

@app.route('/ayuda/checa')
def ayuda_checa():
    return render_template('capacitacion.html')

@app.route('/ayuda/<producto>')
def ayuda_producto(producto):
    p = PRODUCTOS.get(producto)
    if not p:
        abort(404)
    return render_template('ayuda_producto.html', producto=producto, p=p)

@app.route('/ayuda/<producto>/<slug>')
def ayuda_guia(producto, slug):
    p, g = guia(producto, slug)
    if not g:
        abort(404)
    html, toc = contenido(g)
    return render_template('ayuda_guia.html', producto=producto, p=p, g=g, contenido=html, toc=toc)

@app.route('/capacitacion')
def capacitacion():
    # dirección anterior: se conserva con redirección permanente
    return redirect('/ayuda/checa', code=301)

@app.route('/gymfacil')
def gymfacil():
    return render_template('gymfacil.html')

@app.route('/marketing_digital_ia')
def marketing_digital_ia():
    return render_template('marketing_ia.html')

@app.route('/gesac_leasing')
def gesac_leasing():
    return render_template('gesac_leasing.html')




# def get_db_connection():
#     if not DATABASE_URL:
#         raise RuntimeError("DATABASE_URL no está configurada. Configúrala para usar Supabase.")
#     return connect(DATABASE_URL, sslmode="require", row_factory=dict_row)


# def init_testimonios_table():
#     conn = get_db_connection()
#     try:
#         with conn:  # noqa: SIM117
#             with conn.cursor() as cur:
#                 cur.execute(
#                     """
#                     CREATE TABLE IF NOT EXISTS testimonios (
#                     id TEXT PRIMARY KEY,
#                     nombre TEXT NOT NULL,
#                     rol TEXT NOT NULL,
#                     texto TEXT NOT NULL,
#                     fecha TEXT NOT NULL,
#                     aprobado BOOLEAN NOT NULL DEFAULT FALSE
#                     )
#                     """
#                 )
#     finally:
#         conn.close()


# init_testimonios_table()



# Recibir nuevo testimonio
# @app.route('/testimonios/nuevo', methods=['POST'])
# def nuevo_testimonio():
#     data = request.get_json() or {}
#     nombre = data.get('nombre', '').strip()
#     rol = data.get('rol', '').strip()
#     texto = data.get('texto', '').strip()

#     if not nombre or not rol or not texto:
#         return jsonify({'ok': False, 'error': 'Datos incompletos'}), 400

#     nuevo_id = datetime.now().strftime('%Y%m%d%H%M%S%f')  # noqa: DTZ005
#     fecha = datetime.now().strftime('%d/%m/%Y')  # noqa: DTZ005

#     try:
#         conn = get_db_connection()
#         with conn:  # noqa: SIM117
#             with conn.cursor() as cur:
#                 cur.execute(
#                     """
#                     INSERT INTO testimonios (id, nombre, rol, texto, fecha, aprobado)
#                     VALUES (%s, %s, %s, %s, %s, %s)
#                     """,
#                     (nuevo_id, nombre, rol, texto, fecha, False)
#                 )
#         conn.close()
#         return jsonify({'ok': True})
#     except Exception as e:  # noqa: BLE001
#         return jsonify({'ok': False, 'error': str(e)}), 500


# @app.route('/admin/testimonios')
# @login_required
# def admin_testimonios():
#     try:
#         conn = get_db_connection()
#         with conn.cursor() as cur:
#             cur.execute(
#                 """
#                 SELECT id, nombre, rol, texto, fecha, aprobado
#                 FROM testimonios
#                 ORDER BY id DESC
#                 """
#             )
#             testimonios = cur.fetchall()
#         conn.close()
#         return render_template('admin_testimonios.html', testimonios=testimonios)
#     except Exception as e:  # noqa: BLE001
#         return f"Error cargando testimonios: {e}", 500


# @app.route('/admin/testimonios/aprobar/<id>', methods=['POST'])
# @login_required
# def aprobar_testimonio(id):
#     try:
#         conn = get_db_connection()
#         with conn:  # noqa: SIM117
#             with conn.cursor() as cur:
#                 cur.execute(
#                     "UPDATE testimonios SET aprobado = TRUE WHERE id = %s",
#                     (id,)
#                 )
#         conn.close()
#         return jsonify({'ok': True})
#     except Exception as e:  # noqa: BLE001
#         return jsonify({'ok': False, 'error': str(e)}), 500


# @app.route('/admin/testimonios/eliminar/<id>', methods=['POST'])
# @login_required
# def eliminar_testimonio(id):
#     try:
#         conn = get_db_connection()
#         with conn:  # noqa: SIM117
#             with conn.cursor() as cur:
#                 cur.execute(
#                     "DELETE FROM testimonios WHERE id = %s",
#                     (id,)
#                 )
#         conn.close()
#         return jsonify({'ok': True})
#     except Exception as e:  # noqa: BLE001
#         return jsonify({'ok': False, 'error': str(e)}), 500


# @app.route('/testimonios/aprobados')
# def testimonios_aprobados():
#     try:
#         conn = get_db_connection()
#         with conn.cursor() as cur:
#             cur.execute(
#                 """
#                 SELECT id, nombre, rol, texto, fecha, aprobado
#                 FROM testimonios
#                 WHERE aprobado = TRUE
#                 ORDER BY id DESC
#                 """
#             )
#             aprobados = cur.fetchall()
#         conn.close()
#         return jsonify(aprobados)
#     except Exception as e:  # noqa: BLE001
#         return jsonify({'ok': False, 'error': str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
