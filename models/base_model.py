"""
models/base_model.py
────────────────────
Clase base reutilizable para todos los modelos de la aplicación.
"""

from models.database import DatabaseConnector
from utils.exceptions import DatabaseOperationError


class BaseModel:

    def __init__(self, db: DatabaseConnector):
        self.db = db

    def _ejecutar_consulta(self, proc_name: str, args: tuple = ()) -> list:
        success, result = self.db.call_procedure(proc_name, args)
        if not success:
            raise DatabaseOperationError(f"Error en consulta ({proc_name}): {result}")
        return result

    def _ejecutar_transaccion(self, proc_name: str, args: tuple = ()) -> bool:
        success, result = self.db.call_procedure(proc_name, args)
        if not success:
            raise DatabaseOperationError(f"Error en operación ({proc_name}): {result}")
        return True
