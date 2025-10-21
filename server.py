from flask import Flask, render_template, session, redirect, flash
from base.controllers import usuarios, peliculas, comentarios
from datetime import datetime

# Configurar Flask para usar templates en base/templates
app = Flask(__name__, template_folder='base/templates')
app.secret_key = "certificacion_secretkey_2025"  # Cambiar por una clave más segura

# Función helper para templates
@app.template_global()
def moment():
    """Función para obtener la fecha y hora actual en templates"""
    return datetime.now()

# Filtro personalizado para formatear fechas
@app.template_filter('strftime')
def datetime_filter(date, format='%Y-%m-%d'):
    """Filtro personalizado para formatear fechas en templates"""
    if date is None:
        return ""
    return date.strftime(format)

# Registrar blueprints
app.register_blueprint(usuarios.bp)
app.register_blueprint(peliculas.bp)
app.register_blueprint(comentarios.bp)

@app.route('/')
def index():
    """
    Página de inicio - login y registro
    Si el usuario ya está autenticado, redirige al dashboard
    """
    if 'usuario_id' in session:
        return redirect('/dashboard')
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """
    Dashboard del usuario - redirige al catálogo de películas
    """
    if 'usuario_id' not in session:
        flash("Debes iniciar sesión para acceder.", "error")
        return redirect('/')
    return redirect('/peliculas/cine')

@app.route('/salir')
def salir():
    """Cierra la sesión del usuario"""
    session.clear()
    flash("Sesión cerrada exitosamente.", "exito")
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)

