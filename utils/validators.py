"""
utils/validators.py
───────────────────
Funciones auxiliares para validación de entradas de usuario.
"""


def validate_required(value):
    """Valida que un campo no esté vacío o sea None."""
    if value is None:
        return False
    return str(value).strip() != ""


def validate_numeric(value):
    """Valida y convierte un valor a numérico (entero o flotante)."""
    if not validate_required(value):
        return False, None

    val_str = str(value).strip()
    try:
        if "." in val_str:
            return True, float(val_str)
        else:
            return True, int(val_str)
    except ValueError:
        return False, None