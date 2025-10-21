from flask import render_template, redirect, request, session, Blueprint, url_for, flash
from base.models.pelicula_model import Pelicula
from base.models.comentario_model import Comentario
from datetime import datetime

bp = Blueprint('peliculas', __name__, url_prefix='/peliculas')

def usuario_requerido():
    """Verifica si el usuario está autenticado"""
    if 'usuario_id' not in session:
        flash("Debes iniciar sesión para acceder a esta página.", "error")
        return False
    return True
@bp.route('/cine')
def cine():
    """Página principal de CinePedia"""
    if not usuario_requerido():
        return redirect('/')
    peliculas = Pelicula.obtener_todas()
    return render_template('cine.html', peliculas=peliculas)

@bp.route('/cine/nueva')
def nueva_pelicula():
    """Página para agregar una nueva película"""
    if not usuario_requerido():
        return redirect('/')
    return render_template('peliculas/nueva.html')

@bp.route('/cine/editar/<int:id>')
def editar_pelicula(id):
    """Página para editar una película existente"""
    if not usuario_requerido():
        return redirect('/')
    pelicula = Pelicula.obtener_por_id({'id': id})
    if not pelicula:
        flash("Película no encontrada.", "error")
        return redirect(url_for('peliculas.cine'))
    if pelicula.usuario_id != session.get('usuario_id'):
        flash("No tienes permiso para editar esta película.", "error")
        return redirect(url_for('peliculas.ver_pelicula', id=id))
    return render_template('peliculas/editar.html', pelicula=pelicula)

@bp.route('/cine/<int:id>')
def ver_pelicula(id):
    """Página para ver los detalles y comentarios de una película"""
    if not usuario_requerido():
        return redirect('/')
    pelicula = Pelicula.obtener_por_id({'id': id})
    if not pelicula:
        flash("Película no encontrada.", "error")
        return redirect(url_for('peliculas.cine'))
    
    comentarios = Comentario.obtener_por_pelicula(id)
    
    return render_template('peliculas/ver.html', pelicula=pelicula, comentarios=comentarios)


@bp.route('/cine/crear', methods=['POST'])
def crear_pelicula():
    """Crea una nueva película"""
    if not usuario_requerido():
        return redirect('/')
    data = {
        'titulo': request.form.get('titulo', '').strip(),
        'director': request.form.get('director', '').strip(),
        'fecha_estreno': request.form.get('fecha_estreno', '').strip(),
        'sinopsis': request.form.get('sinopsis', '').strip(),
        'usuario_id': session.get('usuario_id')
    }
    if not Pelicula.validar_pelicula(data):
        return redirect(url_for('peliculas.nueva_pelicula'))
    
    if Pelicula.existe_titulo(data['titulo']):
        flash('Ya existe una película con ese título. Por favor elige otro nombre.', 'error_pelicula')
        return redirect(url_for('peliculas.nueva_pelicula'))
    
    Pelicula.guardar_pelicula(data)
    flash('Película creada correctamente', 'exito')
    return redirect(url_for('peliculas.cine'))


@bp.route('/cine/editar/<int:id>', methods=['POST'])
def actualizar_pelicula(id):
    """Actualiza una película existente"""
    if not usuario_requerido():
        return redirect('/')
    pelicula = Pelicula.obtener_por_id({'id': id})
    if not pelicula or pelicula.usuario_id != session.get('usuario_id'):
        flash("No tienes permiso para editar esta película.", "error")
        return redirect(url_for('peliculas.cine'))
    data = {
        'id': id,
        'titulo': request.form.get('titulo', '').strip(),
        'director': request.form.get('director', '').strip(),
        'fecha_estreno': request.form.get('fecha_estreno', '').strip(),
        'sinopsis': request.form.get('sinopsis', '').strip(),
    }
    if not Pelicula.validar_pelicula(data):
        return redirect(url_for('peliculas.editar_pelicula', id=id))
    
    if Pelicula.existe_titulo(data['titulo'], excluir_id=id):
        flash('Ya existe otra película con ese título. Por favor elige otro nombre.', 'error_pelicula')
        return redirect(url_for('peliculas.editar_pelicula', id=id))
    
    Pelicula.editar_pelicula(data)
    flash('Película actualizada correctamente', 'exito')
    return redirect(url_for('peliculas.ver_pelicula', id=id))


@bp.route('/cine/eliminar/<int:id>', methods=['POST'])
def eliminar_pelicula(id):
    """Elimina una película"""
    if not usuario_requerido():
        return redirect('/')
    # Verificar que el usuario sea el creador de la película
    pelicula = Pelicula.obtener_por_id({'id': id})
    if not pelicula or pelicula.usuario_id != session.get('usuario_id'):
        flash("No tienes permiso para eliminar esta película.", "error")
        return redirect(url_for('peliculas.cine'))
    Pelicula.eliminar_pelicula({'id': id})
    flash('Película eliminada correctamente', 'exito')
    return redirect(url_for('peliculas.cine'))

