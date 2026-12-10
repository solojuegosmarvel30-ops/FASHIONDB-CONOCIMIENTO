"""
models/database.py
──────────────────
Conector centralizado a MySQL con soporte para Stored Procedures.
"""

import mysql.connector
from mysql.connector import Error


class DatabaseConnector:
    """Gestiona la conexión y ejecución de Stored Procedures en MySQL."""

    def __init__(self, config: dict):
        self.config = config
        self.connection = None

    def connect(self):
        """Establece la conexión con la base de datos."""
        try:
            self.connection = mysql.connector.connect(**self.config)
            if self.connection.is_connected():
                return True, None
        except Error as e:
            return False, str(e)
        return False, "No se pudo establecer la conexión."

    def disconnect(self):
        """Cierra la conexión activa con la base de datos."""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def get_connection(self):
        """Devuelve la conexión activa actual (reconecta si es necesario)."""
        if not self.connection or not self.connection.is_connected():
            self.connect()
        return self.connection

    def call_procedure(self, proc_name: str, args: tuple = ()):
        """
        Ejecuta un Stored Procedure en MySQL y retorna (success, result).
        - Si el SP retorna filas (SELECT), result es una lista de tuplas.
        - Si es INSERT/UPDATE/DELETE sin resultsets, hace commit y retorna result = [].
        """
        if not self.connection or not self.connection.is_connected():
            ok, err = self.connect()
            if not ok:
                return False, f"Sin conexión a BD: {err}"

        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.callproc(proc_name, args)

            resultados = []
            for result in cursor.stored_results():
                resultados.extend(result.fetchall())

            self.connection.commit()
            return True, resultados
        except Error as e:
            if self.connection:
                try:
                    self.connection.rollback()
                except Error:
                    pass
            return False, str(e)
        finally:
            if cursor:
                cursor.close()


# Alias de compatibilidad
Database = DatabaseConnector
