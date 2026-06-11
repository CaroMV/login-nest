"""
============================================================
  login-nest  -  Registro, login y dashboard en UN SOLO archivo
============================================================
Todo el proyecto vive aquí para que sea fácil de seguir de arriba
a abajo. El orden es:
   1) Configuración (app, bcrypt, base de datos)
   2) Rutas (las URLs de la aplicación)
   3) Arranque del servidor
"""

import re
from flask import Flask, render_template, request, redirect, session, flash
from flask_bcrypt import Bcrypt
from mysqlconnection import connectToMySQL

# ------------------------------------------------------------
# 1) CONFIGURACIÓN
# ------------------------------------------------------------
app = Flask(__name__)
app.secret_key = "clave_secreta_login_nest"   # necesaria para usar session

bcrypt = Bcrypt(app)          # para encriptar contraseñas
DB = "login_nest"             # nombre de la base de datos

# Expresión regular para validar el formato del email
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9.+_-]+@[a-zA-Z0-9._-]+\.[a-zA-Z]+$')


# ------------------------------------------------------------
# 2) RUTAS
# ------------------------------------------------------------

# ----- Página inicial: formularios de registro y login -----
@app.route('/')
def index():
    return render_template('index.html')


# ----- Procesar REGISTRO -----
@app.route('/registro', methods=['POST'])
def registro():
    # --- Validaciones ---
    es_valido = True

    if len(request.form['nombre']) < 2:
        flash("El nombre debe tener al menos 2 caracteres.", "registro")
        es_valido = False
    if len(request.form['apellido']) < 2:
        flash("El apellido debe tener al menos 2 caracteres.", "registro")
        es_valido = False
    if not EMAIL_REGEX.match(request.form['email']):
        flash("El email no es válido.", "registro")
        es_valido = False
    else:
        # Revisar que el email no exista ya en la base de datos
        query = "SELECT * FROM usuarios WHERE email = %(email)s;"
        existe = connectToMySQL(DB).query_db(query, {'email': request.form['email']})
        if existe:
            flash("Ese email ya está registrado.", "registro")
            es_valido = False
    if len(request.form['password']) < 8:
        flash("La contraseña debe tener al menos 8 caracteres.", "registro")
        es_valido = False
    if request.form['password'] != request.form['confirmar']:
        flash("Las contraseñas no coinciden.", "registro")
        es_valido = False

    # Si algo falló, volvemos al formulario
    if not es_valido:
        return redirect('/')

    # --- Crear el usuario ---
    # Encriptamos la contraseña antes de guardarla
    pw_hash = bcrypt.generate_password_hash(request.form['password'])
    query = """
        INSERT INTO usuarios (nombre, apellido, email, password)
        VALUES (%(nombre)s, %(apellido)s, %(email)s, %(password)s);
    """
    data = {
        'nombre': request.form['nombre'],
        'apellido': request.form['apellido'],
        'email': request.form['email'],
        'password': pw_hash,
    }
    id_nuevo = connectToMySQL(DB).query_db(query, data)

    # Guardamos la sesión y entramos al dashboard
    session['id_usuario'] = id_nuevo
    session['nombre'] = request.form['nombre']
    return redirect('/dashboard')


# ----- Procesar LOGIN -----
@app.route('/iniciar_sesion', methods=['POST'])
def iniciar_sesion():
    # Buscamos al usuario por su email
    query = "SELECT * FROM usuarios WHERE email = %(email)s;"
    resultado = connectToMySQL(DB).query_db(query, {'email': request.form['email']})

    # Si no existe el email O la contraseña no coincide -> mismo mensaje
    if not resultado:
        flash("Email o contraseña incorrectos.", "login")
        return redirect('/')

    usuario = resultado[0]
    if not bcrypt.check_password_hash(usuario['password'], request.form['password']):
        flash("Email o contraseña incorrectos.", "login")
        return redirect('/')

    # Login correcto: guardamos sesión
    session['id_usuario'] = usuario['id']
    session['nombre'] = usuario['nombre']
    return redirect('/dashboard')


# ----- DASHBOARD (solo si hay sesión iniciada) -----
@app.route('/dashboard')
def dashboard():
    # Si no hay sesión, lo mandamos al inicio
    if 'id_usuario' not in session:
        return redirect('/')

    # Traemos los datos del usuario logueado
    query = "SELECT * FROM usuarios WHERE id = %(id)s;"
    resultado = connectToMySQL(DB).query_db(query, {'id': session['id_usuario']})
    usuario = resultado[0]
    return render_template('dashboard.html', usuario=usuario)


# ----- CERRAR SESIÓN -----
@app.route('/cerrar_sesion')
def cerrar_sesion():
    session.clear()
    return redirect('/')


# ------------------------------------------------------------
# 3) ARRANQUE DEL SERVIDOR
# ------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)
