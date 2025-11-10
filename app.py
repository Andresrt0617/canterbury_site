import os
import json
import requests
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename

# === Paths base ===
BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
DATA_DIR = BASE_DIR / "data"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

# === Archivos de datos (coinciden con tu carpeta /data) ===
EVENTOS_BOGOTA       = DATA_DIR / "eventos_bogota.json"
EVENTOS_MEDELLIN     = DATA_DIR / "eventos_medellin.json"
PELICULAS_BOGOTA     = DATA_DIR / "peliculas_bogota.json"
PELICULAS_MEDELLIN   = DATA_DIR / "peliculas_medellin.json"
PRODUCTOS_BOGOTA     = DATA_DIR / "productos_bogota.json"
PRODUCTOS_MEDELLIN   = DATA_DIR / "productos_medellin.json"
RESERVAS_JSON        = DATA_DIR / "reservas.json"

# Inicializa archivos si no existen
def _save_json(path: Path, data):
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    tmp.replace(path)

for path, default in [
    (EVENTOS_BOGOTA, []),
    (EVENTOS_MEDELLIN, []),
    (PELICULAS_BOGOTA, []),
    (PELICULAS_MEDELLIN, []),
    (PRODUCTOS_BOGOTA, {}),
    (PRODUCTOS_MEDELLIN, {}),
    (RESERVAS_JSON, []),
]:
    if not path.exists():
        _save_json(path, default)

def load_json(path: Path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return default

# === App ===
app = Flask(__name__, template_folder=str(TEMPLATES_DIR), static_folder=str(STATIC_DIR))
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret")
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)

# === Utilidades ===
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def handle_upload(field_name: str):
    file = request.files.get(field_name)
    if not file or file.filename == "":
        return None
    if not allowed_file(file.filename):
        flash("Formato no permitido. Usa png, jpg, jpeg, gif, webp.", "error")
        return None
    filename = secure_filename(file.filename)
    stem, ext = os.path.splitext(filename)
    target = UPLOAD_DIR / filename
    i = 1
    while target.exists():
        filename = f"{stem}_{i}{ext}"
        target = UPLOAD_DIR / filename
        i += 1
    file.save(target)
    return filename

def guardar_reserva(ciudad, nombre, telefono, fecha, hora, personas):
    reservas = load_json(RESERVAS_JSON, [])
    reservas.append({
        "ciudad": ciudad,
        "nombre": nombre,
        "telefono": telefono,
        "fecha": fecha,
        "hora": hora,
        "personas": int(personas),
        "created_at": datetime.utcnow().isoformat() + "Z",
        "ip": request.headers.get("X-Forwarded-For", request.remote_addr)
    })
    _save_json(RESERVAS_JSON, reservas)

def enviar_a_bot(nombre, telefono, fecha, hora, personas, ciudad):
    """
    Envía los campos separados al bot Node (index.js) y también
    un campo 'mensaje' por compatibilidad.
    """
    payload = {
        "nombre": nombre,
        "telefono": telefono,
        "fecha": fecha,
        "hora": hora,
        "personas": personas,
        "ciudad": ciudad,
        "mensaje": (
            f"📍 *Reserva desde {ciudad}*\n"
            f"👤 Nombre: {nombre}\n"
            f"📱 Teléfono: {telefono}\n"
            f"📅 Fecha: {fecha}\n"
            f"🕒 Hora: {hora}\n"
            f"👥 Personas: {personas}"
        ),
    }
    try:
        r = requests.post("http://127.0.0.1:4000/send-reserva", json=payload, timeout=8)
        # Considera ok si responde 200
        return r.ok
    except Exception as e:
        print("❌ Error enviando al bot:", e)
        return False

# === Contextos ===
def contexto_bogota():
    return {
        "events": load_json(EVENTOS_BOGOTA, []),
        "peliculas": load_json(PELICULAS_BOGOTA, []),
        "productos_por_categoria": load_json(PRODUCTOS_BOGOTA, {}),
    }

def contexto_medellin():
    events = load_json(EVENTOS_MEDELLIN, [])
    productos_por_categoria = load_json(PRODUCTOS_MEDELLIN, {})
    peliculas = load_json(PELICULAS_MEDELLIN, [])
    return {
        "events": events,
        "productos_por_categoria": productos_por_categoria,
        "peliculas": peliculas,
    }

# === Rutas públicas ===
@app.route("/")
def index():
    return render_template("home.html")

@app.route("/bogota")
def bogota():
    return render_template("bogota.html", **contexto_bogota())

@app.route("/medellin")
def medellin():
    return render_template("medellin.html", **contexto_medellin())

@app.route("/eventos")
def eventos():
    return render_template(
        "eventos.html",
        events_bogota=load_json(EVENTOS_BOGOTA, []),
        events_medellin=load_json(EVENTOS_MEDELLIN, []),
    )

@app.route("/galeria")
def galeria_completa():
    return render_template("galeria_completa.html")

# === Reservas (un endpoint por ciudad) ===
@app.post("/reservar_bogota")
def reservar_bogota():
    if request.form.get("website"):
        return redirect(url_for("bogota"))
    nombre   = request.form.get("nombre", "").strip()
    telefono = request.form.get("telefono", "").strip()
    fecha    = request.form.get("fecha", "").strip()
    hora     = request.form.get("hora", "").strip()
    personas = request.form.get("personas", "1").strip()
    if not (nombre and telefono and fecha and hora and personas):
        flash("Completa todos los campos de la reserva.", "error")
        return redirect(url_for("bogota") + "#reservas")
    guardar_reserva("Bogotá", nombre, telefono, fecha, hora, personas)
    ok = enviar_a_bot(nombre, telefono, fecha, hora, personas, "Bogotá")
    flash("✅ Reserva enviada por WhatsApp." if ok else "⚠️ Reserva guardada, pero no se pudo contactar con WhatsApp.",
          "success" if ok else "error")
    return redirect(url_for("bogota") + "#reservas")

# IMPORTANTE: el endpoint se llama reservar_medellin_post (ajusta medellin.html)
@app.route("/reservar_medellin", methods=["POST"], endpoint="reservar_medellin_post")
def reservar_medellin_post():
    if request.form.get("website"):
        return redirect(url_for("medellin"))
    nombre   = request.form.get("nombre", "").strip()
    telefono = request.form.get("telefono", "").strip()
    fecha    = request.form.get("fecha", "").strip()
    hora     = request.form.get("hora", "").strip()
    personas = request.form.get("personas", "1").strip()
    if not (nombre and telefono and fecha and hora and personas):
        flash("Completa todos los campos de la reserva.", "error")
        return redirect(url_for("medellin") + "#reservas")
    guardar_reserva("Medellín", nombre, telefono, fecha, hora, personas)
    ok = enviar_a_bot(nombre, telefono, fecha, hora, personas, "Medellín")
    flash("✅ Reserva enviada por WhatsApp." if ok else "⚠️ Reserva guardada, pero no se pudo contactar con WhatsApp.",
          "success" if ok else "error")
    return redirect(url_for("medellin") + "#reservas")

# === Admin simple ===
@app.route("/admin")
def admin_home():
    return render_template("admin.html")

@app.route("/admin/eventos")
def admin_eventos():
    ciudad = request.args.get("ciudad", "bogota").lower()
    file = EVENTOS_BOGOTA if ciudad == "bogota" else EVENTOS_MEDELLIN
    eventos = load_json(file, [])
    return render_template("admin_eventos.html", ciudad=ciudad, eventos=eventos)

@app.post("/admin/eventos/agregar")
def admin_eventos_agregar():
    ciudad = request.form.get("ciudad", "bogota").lower()
    file = EVENTOS_BOGOTA if ciudad == "bogota" else EVENTOS_MEDELLIN
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    image_name = handle_upload("image") or request.form.get("image_name", "").strip()
    if not title:
        flash("El evento necesita un título.", "error")
        return redirect(url_for("admin_eventos", ciudad=ciudad))
    eventos = load_json(file, [])
    eventos.append({"title": title, "description": description, "image": image_name})
    _save_json(file, eventos)
    flash("Evento agregado.", "success")
    return redirect(url_for("admin_eventos", ciudad=ciudad))

@app.post("/admin/eventos/eliminar/<int:index>")
def admin_eventos_eliminar(index):
    ciudad = request.form.get("ciudad", "bogota").lower()
    file = EVENTOS_BOGOTA if ciudad == "bogota" else EVENTOS_MEDELLIN
    eventos = load_json(file, [])
    if 0 <= index < len(eventos):
        eventos.pop(index)
        _save_json(file, eventos)
        flash("Evento eliminado.", "success")
    return redirect(url_for("admin_eventos", ciudad=ciudad))

@app.route("/admin/peliculas")
def admin_peliculas():
    peliculas = load_json(PELICULAS_BOGOTA, [])
    return render_template("admin_peliculas.html", peliculas=peliculas)

@app.post("/admin/peliculas/agregar")
def admin_peliculas_agregar():
    titulo = request.form.get("titulo", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    imagen = handle_upload("imagen") or request.form.get("imagen_nombre", "").strip()
    if not titulo:
        flash("La película necesita título.", "error")
        return redirect(url_for("admin_peliculas"))
    peliculas = load_json(PELICULAS_BOGOTA, [])
    peliculas.append({"titulo": titulo, "descripcion": descripcion, "imagen": imagen})
    _save_json(PELICULAS_BOGOTA, peliculas)
    flash("Película agregada.", "success")
    return redirect(url_for("admin_peliculas"))

@app.post("/admin/peliculas/eliminar/<int:index>")
def admin_peliculas_eliminar(index):
    peliculas = load_json(PELICULAS_BOGOTA, [])
    if 0 <= index < len(peliculas):
        peliculas.pop(index)
        _save_json(PELICULAS_BOGOTA, peliculas)
        flash("Película eliminada.", "success")
    return redirect(url_for("admin_peliculas"))

@app.route("/admin/menu")
def admin_menu():
    ciudad = request.args.get("ciudad", "bogota").lower()
    file = PRODUCTOS_BOGOTA if ciudad == "bogota" else PRODUCTOS_MEDELLIN
    menu = load_json(file, {})  # {categoria: [{nombre, imagen}]}
    categorias = sorted(menu.keys())
    return render_template("admin_menu.html", ciudad=ciudad, menu=menu, categorias=categorias)

@app.post("/admin/menu/agregar")
def admin_menu_agregar():
    ciudad = request.form.get("ciudad", "bogota").lower()
    file = PRODUCTOS_BOGOTA if ciudad == "bogota" else PRODUCTOS_MEDELLIN
    categoria = request.form.get("categoria", "General").strip() or "General"
    nombre = request.form.get("nombre", "").strip()
    imagen = handle_upload("imagen") or request.form.get("imagen_nombre", "").strip()
    if not nombre:
        flash("El producto necesita nombre.", "error")
        return redirect(url_for("admin_menu", ciudad=ciudad))
    menu = load_json(file, {})
    menu.setdefault(categoria, [])
    menu[categoria].append({"nombre": nombre, "imagen": imagen})
    _save_json(file, menu)
    flash("Producto agregado al menú.", "success")
    return redirect(url_for("admin_menu", ciudad=ciudad))

@app.post("/admin/menu/eliminar")
def admin_menu_eliminar():
    ciudad = request.form.get("ciudad", "bogota").lower()
    file = PRODUCTOS_BOGOTA if ciudad == "bogota" else PRODUCTOS_MEDELLIN
    categoria = request.form.get("categoria", "").strip()
    index = int(request.form.get("index", "-1"))
    menu = load_json(file, {})
    if categoria in menu and 0 <= index < len(menu[categoria]):
        menu[categoria].pop(index)
        if not menu[categoria]:
            del menu[categoria]
        _save_json(file, menu)
        flash("Producto eliminado.", "success")
    return redirect(url_for("admin_menu", ciudad=ciudad))

# === Health ===
@app.get("/healthz")
def healthz():
    return jsonify(ok=True, time=datetime.utcnow().isoformat() + "Z")

# === Run (solo desarrollo) ===
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
