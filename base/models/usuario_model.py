from base.config.mysqlconnection import connectToMySQL
from flask import flash, session
from bcrypt import hashpw, gensalt, checkpw
import re


EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9.+_-]+@[a-zA-Z0-9._-]+\.[a-zA-Z]+$')

class Usuario:
    """Clase que representa un usuario y maneja la lógica relacionada con los usuarios en la base de datos."""
    db = 'dbAlexander' 
    def __init__(self, data):
        """Constructor: inicializa los atributos del usuario a partir de un diccionario de datos."""
        self.id = data['id']
        self.nombre = data['nombre'].capitalize()
        self.apellido = data['apellido'].capitalize()
        self.email = data['email']
        self.password = data['password']
        self.creado_en = data['creado_en']
        self.actualizado_en = data['actualizado_en']

    @classmethod 
    def guardar_usuario(cls, data):
        """Guarda un nuevo usuario en la base de datos."""
        data['nombre'] = data['nombre'].capitalize()
        data['apellido'] = data['apellido'].capitalize()
        query = """
            INSERT INTO usuarios (nombre, apellido, email, password)
            VALUES (%(nombre)s, %(apellido)s, %(email)s, %(password)s);
        """
        resultado = connectToMySQL(cls.db).query_db(query, data)
        return resultado
    
    @classmethod
    def obtener_por_email(cls, data):
        """Obtiene un usuario de la base de datos por su correo electrónico."""
        query = "SELECT * FROM usuarios WHERE email = %(email)s;"
        resultado = connectToMySQL(cls.db).query_db(query, data)
        if not resultado:
            return None
        return cls(resultado[0])
    
    @classmethod
    def obtener_por_id(cls, data):
        """Obtiene un usuario de la base de datos por su ID."""
        query = "SELECT * FROM usuarios WHERE id = %(id)s;"
        resultado = connectToMySQL(cls.db).query_db(query, data)
        if not resultado:
            return None
        return cls(resultado[0])

    @classmethod
    def obtener_todos_excepto(cls, usuario_excluido_id):
        """
        Obtiene todos los usuarios excepto el especificado
        Útil para mostrar lista de tutores disponibles
        
        Args:
            usuario_excluido_id (int): ID del usuario a excluir de la lista
            
        Returns:
            list: Lista de objetos Usuario disponibles como tutores
        """
        query = """
            SELECT * FROM usuarios 
            WHERE id != %(usuario_id)s AND activo = TRUE
            ORDER BY nombre, apellido;
        """
        resultado = connectToMySQL(cls.db).query_db(query, {"usuario_id": usuario_excluido_id})
        return [cls(usuario) for usuario in resultado] if resultado else []
    
    @staticmethod 
    def validar_usuario(usuario):
        """
        Valida los datos del formulario de registro de usuario.
        Retorna True si los datos son válidos, de lo contrario retorna False.
        """
        is_valid = True
        query = "SELECT * FROM usuarios WHERE email = %(email)s;"
        resultado = connectToMySQL(Usuario.db).query_db(query, usuario)
        if resultado:
            flash("El correo electrónico ya está registrado.", "registro")
            is_valid = False
        if not EMAIL_REGEX.match(usuario['email']):
            flash("Correo electrónico inválido.", "registro")
            is_valid = False
        if len(usuario['nombre']) < 3:
            flash("El nombre debe tener al menos 3 caracteres.", "registro")
            is_valid = False
        if len(usuario['apellido']) < 3:
            flash("El apellido debe tener al menos 3 caracteres.", "registro")
            is_valid = False
        if len(usuario['password']) < 8:
            flash("La contraseña debe tener al menos 8 caracteres.", "registro")
            is_valid = False
        confirm = usuario.get('password_confirm') or usuario.get('confirm_password')
        if confirm is None or usuario['password'] != confirm:
            flash("Las contraseñas no coinciden.", "registro")
            is_valid = False
        return is_valid
    
    @staticmethod
    def validar_login(usuario):
        """
        Valida los datos del formulario de inicio de sesión
        Devuelve True si el usuario existe y la contraseña es correcta, de lo contrario False
        """
        is_valid = True
        user_in_db = Usuario.obtener_por_email(usuario)
        if not user_in_db:
            flash("Correo electrónico no registrado.", "login")
            is_valid = False
        else:
            password_ingresada = usuario['password'].encode('utf-8')
            password_bd = user_in_db.password.encode('utf-8')
            
            if not checkpw(password_ingresada, password_bd):
                flash("Contraseña incorrecta.", "login")
                is_valid = False
        return is_valid
    
