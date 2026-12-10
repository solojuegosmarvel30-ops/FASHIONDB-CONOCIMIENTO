"""
models/tiendas_model.py
───────────────────────
Modelo para Tiendas: ejecuta procedimientos almacenados heredando de BaseModel.
"""

from models.base_model import BaseModel


class TiendasModel(BaseModel):

    def __init__(self, db):
        super().__init__(db)

    def get_all(self):
        return self._ejecutar_consulta("sp_listar_tiendas")

    def get_by_id(self, codigo_tienda):
        return self._ejecutar_consulta("sp_buscar_tienda_id", (codigo_tienda,))

    def search_by_text(self, texto):
        return self._ejecutar_consulta("sp_buscar_tienda_texto", (texto,))

    def insert(
        self,
        codigo_tienda,
        nombre,
        ubicacion,
        tamano_m2,
        fecha_apertura,
        horario,
        responsable,
        numero_empleados,
        ventas_promedio_mensuales,
        capacidad_almacenamiento,
    ):
        return self._ejecutar_transaccion(
            "sp_insertar_tienda",
            (
                codigo_tienda,
                nombre,
                ubicacion,
                tamano_m2,
                fecha_apertura,
                horario,
                responsable,
                numero_empleados,
                ventas_promedio_mensuales,
                capacidad_almacenamiento,
            ),
        )

    def update(
        self,
        codigo_tienda,
        nombre,
        ubicacion,
        tamano_m2,
        fecha_apertura,
        horario,
        responsable,
        numero_empleados,
        ventas_promedio_mensuales,
        capacidad_almacenamiento,
    ):
        return self._ejecutar_transaccion(
            "sp_actualizar_tienda",
            (
                codigo_tienda,
                nombre,
                ubicacion,
                tamano_m2,
                fecha_apertura,
                horario,
                responsable,
                numero_empleados,
                ventas_promedio_mensuales,
                capacidad_almacenamiento,
            ),
        )

    def delete(self, codigo_tienda):
        return self._ejecutar_transaccion("sp_eliminar_tienda", (codigo_tienda,))
