"""
models/disenador_model.py
─────────────────────────
Modelo para Diseñadores: interactúa con la base de datos heredando de BaseModel.
"""

from models.base_model import BaseModel


class DisenadorModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def get_all(self):
        return self._ejecutar_consulta("sp_listar_disenadores")

    def get_by_id(self, id_disenador):
        return self._ejecutar_consulta("sp_buscar_disenador_id", (id_disenador,))

    def search_by_text(self, texto):
        return self._ejecutar_consulta("sp_buscar_disenador_texto", (texto,))

    def insert(self, nombres, apellidos, especialidad, anos_experiencia, imagen=""):
        return self._ejecutar_transaccion(
            "sp_insertar_disenador",
            (nombres, apellidos, especialidad, anos_experiencia, imagen)
        )

    def update(self, id_disenador, nombres, apellidos, especialidad, anos_experiencia, imagen=""):
        return self._ejecutar_transaccion(
            "sp_actualizar_disenador",
            (id_disenador, nombres, apellidos, especialidad, anos_experiencia, imagen)
        )

    def delete(self, id_disenador):
        return self._ejecutar_transaccion("sp_eliminar_disenador", (id_disenador,))
