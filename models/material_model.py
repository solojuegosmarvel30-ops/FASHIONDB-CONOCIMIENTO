"""
models/material_model.py
────────────────────────
Modelo para Materiales: ejecuta procedimientos almacenados con control de transacciones, heredando de BaseModel.
"""

from models.base_model import BaseModel


class MaterialModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def get_all(self):
        return self._ejecutar_consulta("sp_listar_materiales")

    def get_by_id(self, codigo_material):
        return self._ejecutar_consulta("sp_buscar_material_id", (codigo_material,))

    def search_by_text(self, texto):
        return self._ejecutar_consulta("sp_buscar_material_texto", (texto,))

    def insert(self, codigo, tipo, nombre, descripcion, composicion, origen, proveedor, unidad, precio, tiempo, stock):
        return self._ejecutar_transaccion(
            "sp_insertar_material",
            (codigo, tipo, nombre, descripcion, composicion, origen, proveedor, unidad, precio, tiempo, stock)
        )

    def update(self, codigo, tipo, nombre, descripcion, composicion, origen, proveedor, unidad, precio, tiempo, stock):
        return self._ejecutar_transaccion(
            "sp_actualizar_material",
            (codigo, tipo, nombre, descripcion, composicion, origen, proveedor, unidad, precio, tiempo, stock)
        )

    def delete(self, codigo_material):
        return self._ejecutar_transaccion("sp_eliminar_material", (codigo_material,))
