"""
models/ventas_model.py
──────────────────────
Modelo para Ventas: gestiona consultas y transacciones adaptado a numero_transaccion.
"""

import json
from models.base_model import BaseModel


class VentasModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def get_all(self):
        return self._ejecutar_consulta("sp_listar_ventas")

    def get_by_id(self, numero_transaccion):
        return self._ejecutar_consulta("sp_buscar_venta_id", (numero_transaccion,))

    def get_detalle_venta(self, numero_transaccion):
        return self._ejecutar_consulta("sp_listar_detalle_venta", (numero_transaccion,))

    def registrar_venta(self, codigo_tienda, cliente, vendedor, forma_pago, total, tipo_comprobante, detalles_lista):
        detalles_json = json.dumps(detalles_lista)
        return self._ejecutar_transaccion(
            "sp_registrar_venta_completa",
            (codigo_tienda, cliente, vendedor, forma_pago, total, tipo_comprobante, detalles_json)
        )
