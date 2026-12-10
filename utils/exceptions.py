"""
utils/exceptions.py
───────────────────
Excepciones personalizadas para el manejo de errores de validación y base de datos.
"""

class FashionDBError(Exception):
    """Excepción base para errores propios de la aplicación."""
    pass


class ValidationError(FashionDBError):
    """Se lanza cuando un dato de entrada no cumple con las reglas de negocio."""
    pass


class DatabaseOperationError(FashionDBError):
    """Se lanza cuando falla una operación o procedimiento almacenado en la BD."""
    pass