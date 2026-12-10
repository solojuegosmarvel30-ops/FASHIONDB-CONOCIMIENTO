"""
models/insumo_model.py
──────────────────────
Modelo de datos para la gestión de Proveedores e Insumos (Materia Prima / Avíos).
"""

from models.base_model import BaseModel


class InsumoModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def _get_connection(self):
        return self.db.get_connection() if hasattr(self.db, "get_connection") else self.db.connection

    # ─────────────────────────────────────────
    # SECCIÓN: PROVEEDORES
    # ─────────────────────────────────────────

    def listar_proveedores(self):
        """Obtiene la lista de proveedores activos para asociarlos a los insumos."""
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id_proveedor, nombre_empresa, contacto, telefono, email "
                    "FROM proveedores WHERE LOWER(estado) = 'activo'"
                )
                return cursor.fetchall()
        except Exception as e:
            print(f"[ERROR] Error al listar proveedores: {e}")
            return []

    def guardar_proveedor(self, id_proveedor, nombre_empresa, contacto, telefono, email, direccion):
        """Registra o actualiza un proveedor en la base de datos."""
        connection = None
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                if not id_proveedor:
                    query = """
                        INSERT INTO proveedores (nombre_empresa, contacto, telefono, email, direccion) 
                        VALUES (%s, %s, %s, %s, %s)
                    """
                    cursor.execute(query, (nombre_empresa, contacto, telefono, email, direccion))
                else:
                    query = """
                        UPDATE proveedores 
                        SET nombre_empresa = %s, contacto = %s, telefono = %s, email = %s, direccion = %s
                        WHERE id_proveedor = %s
                    """
                    cursor.execute(query, (nombre_empresa, contacto, telefono, email, direccion, id_proveedor))
                connection.commit()
                return True, "Proveedor guardado exitosamente."
        except Exception as e:
            if connection:
                try:
                    connection.rollback()
                except Exception:
                    pass
            return False, str(e)

    # ─────────────────────────────────────────
    # SECCIÓN: INSUMOS (MATERIAS PRIMAS)
    # ─────────────────────────────────────────

    def listar_insumos(self):
        """Lista todos los insumos activos mediante el procedimiento almacenado."""
        try:
            return self._ejecutar_consulta("sp_listar_insumos")
        except Exception as e:
            print(f"[ERROR] Error al listar insumos: {e}")
            return []

    def guardar_insumo(self, datos):
        """Guarda o actualiza un insumo utilizando el procedimiento almacenado sp_guardar_insumo."""
        connection = None
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.callproc("sp_guardar_insumo", datos)
                connection.commit()
                return True, "Insumo guardado exitosamente."
        except Exception as e:
            if connection:
                try:
                    connection.rollback()
                except Exception:
                    pass
            return False, str(e)

    def eliminar_insumo(self, id_insumo):
        """Realiza una eliminación lógica (cambia estado a Inactivo) de un insumo."""
        connection = None
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute("UPDATE insumos SET estado = 'Inactivo' WHERE id_insumo = %s", (id_insumo,))
                connection.commit()
                return True, "Insumo dado de baja exitosamente."
        except Exception as e:
            if connection:
                try:
                    connection.rollback()
                except Exception:
                    pass
            return False, str(e)
