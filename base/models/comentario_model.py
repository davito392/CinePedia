from base.config.mysqlconnection import connectToMySQL
from flask import flash
from datetime import datetime

class Comentario:
    def __init__(self, data):
        self.id = data.get('id')
        self.contenido = data.get('comentario') or data.get('contenido')  
        self.pelicula_id = data.get('pelicula_id')
        self.usuario_id = data.get('autor_id') or data.get('usuario_id') 
        self.fecha_creacion = data.get('creado_en') or data.get('fecha_creacion')

    @classmethod
    def crear(cls, data):
        query = "INSERT INTO comentarios (comentario, pelicula_id, autor_id, creado_en) VALUES (%(contenido)s, %(pelicula_id)s, %(usuario_id)s, NOW())"
        return connectToMySQL('dbAlexander').query_db(query, data)

    @classmethod
    def obtener_por_pelicula(cls, pelicula_id):
        query = """
            SELECT c.*, u.nombre, u.apellido 
            FROM comentarios c 
            JOIN usuarios u ON c.autor_id = u.id 
            WHERE c.pelicula_id = %(pelicula_id)s 
            ORDER BY c.creado_en DESC
        """
        results = connectToMySQL('dbAlexander').query_db(query, {'pelicula_id': pelicula_id})
        comentarios = []
        if results:
            for row in results:
                comentario = cls(row)
                comentario.nombre_usuario = f"{row['nombre']} {row['apellido']}"
                comentarios.append(comentario)
        return comentarios

    @classmethod
    def eliminar(cls, id):
        query = "DELETE FROM comentarios WHERE id = %(id)s"
        return connectToMySQL('dbAlexander').query_db(query, {'id': id})

    @staticmethod
    def validar_comentario(comentario):
        if len(comentario) < 5:
            flash("El comentario debe tener al menos 5 caracteres.", "error")
            return False
        return True
    
    