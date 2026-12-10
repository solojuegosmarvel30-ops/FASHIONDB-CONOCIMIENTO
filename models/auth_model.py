"""
models/auth_model.py
────────────────────
Modelo de Autenticación y Auditoría para control de acceso y bitácora del sistema.
"""

from models.base_model import BaseModel


class AuthModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def _get_connection(self):
        return self.db.get_connection() if hasattr(self.db, "get_connection") else self.db.connection

    def validar_credenciales(self, username, password):
        """Valida usuario y contraseña conectándose de forma segura a la base de datos."""
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                query = (
                    "SELECT id_usuario, username, username AS nombre_completo, rol "
                    "FROM usuarios "
                    "WHERE username = %s AND password = %s AND LOWER(estado) = 'activo'"
                )
                cursor.execute(query, (username, password))
                return cursor.fetchone()
        except Exception as e:
            print(f"[ERROR] Error en validación de credenciales: {e}")
            return None

    def registrar_log(self, usuario, modulo, accion, detalle):
        """Registra una acción en la tabla de auditoría con persistencia garantizada."""
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                query = "INSERT INTO auditoria (usuario, modulo, accion, detalle) VALUES (%s, %s, %s, %s)"
                cursor.execute(query, (usuario, modulo, accion, detalle))
                connection.commit()
        except Exception as e:
            print(f"[ERROR] Error crítico al registrar auditoría: {e}")
