"""
models/prenda_model.py
──────────────────────
Modelo para Prendas: ejecuta procedimientos almacenados heredando de BaseModel.
"""

from models.base_model import BaseModel


class PrendaModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def get_all(self):
        return self._ejecutar_consulta("sp_listar_prendas")

    def get_by_id(self, codigo_prenda):
        return self._ejecutar_consulta("sp_buscar_prenda_id", (codigo_prenda,))

    def search_by_text(self, texto):
        return self._ejecutar_consulta("sp_buscar_prenda_texto", (texto,))

    def insert(self, codigo, nombre, categoria, linea, temporada, descripcion, precio, id_disenador, imagen=""):
        return self._ejecutar_transaccion(
            "sp_insertar_prenda",
            (codigo, nombre, categoria, linea, temporada, descripcion, precio, id_disenador, imagen)
        )

    def update(self, codigo, nombre, categoria, linea, temporada, descripcion, precio, id_disenador, imagen=""):
        return self._ejecutar_transaccion(
            "sp_actualizar_prenda",
            (codigo, nombre, categoria, linea, temporada, descripcion, precio, id_disenador, imagen)
        )

    def delete(self, codigo_prenda):
        return self._ejecutar_transaccion("sp_eliminar_prenda", (codigo_prenda,))
