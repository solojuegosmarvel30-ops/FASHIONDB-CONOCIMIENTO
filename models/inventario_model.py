"""
models/inventario_model.py
──────────────────────────
Modelo para Inventario: ejecuta procedimientos almacenados heredando de BaseModel.
"""

from models.base_model import BaseModel


class InventarioModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def get_all(self):
        return self._ejecutar_consulta("sp_listar_inventario")

    def search_by_text(self, texto):
        return self._ejecutar_consulta("sp_buscar_inventario_texto", (texto,))

    def insert(self, codigo_tienda, codigo_prenda, talla, color, cantidad, ubicacion, precio, reposicion):
        return self._ejecutar_transaccion(
            "sp_insertar_inventario",
            (codigo_tienda, codigo_prenda, talla, color, cantidad, ubicacion, precio, reposicion)
        )

    def update(self, codigo_tienda, codigo_prenda, talla, color, cantidad, ubicacion, precio, reposicion):
        return self._ejecutar_transaccion(
            "sp_actualizar_inventario",
            (codigo_tienda, codigo_prenda, talla, color, cantidad, ubicacion, precio, reposicion)
        )

    def delete(self, codigo_tienda, codigo_prenda, talla, color):
        return self._ejecutar_transaccion(
            "sp_eliminar_inventario",
            (codigo_tienda, codigo_prenda, talla, color)
        )
