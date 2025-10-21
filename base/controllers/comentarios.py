from base.models.comentario_model import Comentario
from base.models.pelicula_model import Pelicula
from flask import render_template, redirect, request, session, Blueprint, url_for, flash
from datetime import datetime

bp = Blueprint('comentarios', __name__, url_prefix='/comentarios')

def usuario_requerido():
    """Verifica si el usuario está autenticado"""
    if 'usuario_id' not in session:
        flash("Debes iniciar sesión para acceder a esta página.", "error")
        return False
    return True

@bp.route('/cine/<int:pelicula_id>', methods=['POST'])
def crear_comentario(pelicula_id):
    """Crea un nuevo comentario para una película"""
    if not usuario_requerido():
        return redirect('/')

    pelicula = Pelicula.obtener_por_id({'id': pelicula_id})
    if pelicula and pelicula.usuario_id == session.get('usuario_id'):
        flash("No puedes comentar tu propia publicación.", "error")
        return redirect(url_for('peliculas.ver_pelicula', id=pelicula_id))

    contenido = request.form.get('contenido', '').strip()
    
    if not Comentario.validar_comentario(contenido):
        return redirect(url_for('peliculas.ver_pelicula', id=pelicula_id))
    

    data = {
        'contenido': contenido,
        'pelicula_id': pelicula_id,
        'usuario_id': session['usuario_id'],
        'fecha_creacion': datetime.now()
    }
    
    Comentario.crear(data)
    flash("Comentario agregado exitosamente.", "exito")
    
    return redirect(url_for('peliculas.ver_pelicula', id=pelicula_id))

@bp.route('/eliminar/<int:id>', methods=['POST'])
def eliminar_comentario(id):
    """Elimina un comentario"""
    if not usuario_requerido():
        return redirect('/')
    pelicula_id = request.form.get('pelicula_id')
    Comentario.eliminar(id)
    flash("Comentario eliminado exitosamente.", "exito")
    
    return redirect(url_for('peliculas.ver_pelicula', id=pelicula_id))

