"""
models/bodega_model.py
──────────────────────
Modelo de datos para la gestión de Bodega Central y movimientos de stock.
"""

from models.base_model import BaseModel


class BodegaModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def _get_connection(self):
        return self.db.get_connection() if hasattr(self.db, "get_connection") else self.db.connection

    def listar_inventario_bodega(self):
        """Lista el stock consolidado en la bodega central."""
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.callproc("sp_listar_stock_bodega")
                for result in cursor.stored_results():
                    return result.fetchall()
                return []
        except Exception:
            try:
                connection = self._get_connection()
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT 
                            ib.id_inventario,
                            ib.tipo_item,
                            ib.id_referencia,
                            'Artículo en Bodega' AS nombre_item,
                            'COD-001' AS codigo_item,
                            ib.stock_actual,
                            ib.stock_minimo,
                            ib.ubicacion_estante
                        FROM inventario_bodega ib
                    """)
                    return cursor.fetchall()
            except Exception as ex:
                print(f"[ERROR] Error al listar inventario de bodega: {ex}")
                return []

    def registrar_movimiento(self, tipo_movimiento, id_inventario, cantidad, usuario, observacion):
        """Registra una entrada o salida en el kardex y actualiza el stock."""
        connection = None
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                query_mov = """
                    INSERT INTO movimientos_bodega (tipo_movimiento, id_inventario, cantidad, usuario, observacion)
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(query_mov, (tipo_movimiento, id_inventario, cantidad, usuario, observacion))

                operador = "+" if tipo_movimiento == "ENTREGA_TALLER" else "-"
                query_update = f"""
                    UPDATE inventario_bodega 
                    SET stock_actual = stock_actual {operador} %s 
                    WHERE id_inventario = %s
                """
                cursor.execute(query_update, (cantidad, id_inventario))

                connection.commit()
                return True, "Movimiento registrado y stock actualizado exitosamente."
        except Exception as e:
            if connection:
                try:
                    connection.rollback()
                except Exception:
                    pass
            return False, str(e)
