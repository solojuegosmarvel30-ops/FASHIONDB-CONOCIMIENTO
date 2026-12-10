"""
models/talleres_model.py
────────────────────────
Modelo para Talleres: ejecuta procedimientos almacenados heredando de BaseModel.
"""

from models.base_model import BaseModel


class TalleresModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def get_all(self):
        return self._ejecutar_consulta("sp_listar_talleres")

    def get_by_id(self, codigo_taller):
        return self._ejecutar_consulta("sp_buscar_taller_id", (codigo_taller,))

    def search_by_text(self, texto):
        return self._ejecutar_consulta("sp_buscar_taller_texto", (texto,))

    def insert(
        self,
        codigo_taller,
        nombre,
        direccion,
        telefono,
        correo_electronico,
        contacto_principal,
        especialidad,
        capacidad_produccion,
        calidad_habitual,
        condiciones_contractuales,
    ):
        return self._ejecutar_transaccion(
            "sp_insertar_taller",
            (
                codigo_taller,
                nombre,
                direccion,
                telefono,
                correo_electronico,
                contacto_principal,
                especialidad,
                capacidad_produccion,
                calidad_habitual,
                condiciones_contractuales,
            ),
        )

    def update(
        self,
        codigo_taller,
        nombre,
        direccion,
        telefono,
        correo_electronico,
        contacto_principal,
        especialidad,
        capacidad_produccion,
        calidad_habitual,
        condiciones_contractuales,
    ):
        return self._ejecutar_transaccion(
            "sp_actualizar_taller",
            (
                codigo_taller,
                nombre,
                direccion,
                telefono,
                correo_electronico,
                contacto_principal,
                especialidad,
                capacidad_produccion,
                calidad_habitual,
                condiciones_contractuales,
            ),
        )

    def delete(self, codigo_taller):
        return self._ejecutar_transaccion("sp_eliminar_taller", (codigo_taller,))
