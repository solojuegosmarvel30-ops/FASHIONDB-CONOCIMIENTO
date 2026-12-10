"""
controllers/inventario_controller.py
────────────────────────────────────
Controlador de consola para Inventario: coordina los modelos de Tiendas, Prendas e Inventario.
"""

from datetime import datetime
from models.inventario_model import InventarioModel
from models.tiendas_model import TiendasModel
from models.prenda_model import PrendaModel
from utils.exceptions import ValidationError
from utils.validators import validate_required, validate_numeric


class InventarioController:

    def __init__(self, db, view=None):
        self.db = db
        self.view = view
        self.model = InventarioModel(db)
        self.tiendas_model = TiendasModel(db)
        self.prenda_model = PrendaModel(db)

    def cargar_catalogos(self):
        try:
            tiendas = self.tiendas_model.get_all()
            prendas = self.prenda_model.get_all()
            print("\n--- TIENDAS DISPONIBLES ---")
            if not tiendas:
                print("No hay tiendas registradas.")
            else:
                for t in tiendas:
                    print(t)

            print("\n--- PRENDAS DISPONIBLES ---")
            if not prendas:
                print("No hay prendas registradas.")
            else:
                for p in prendas:
                    print(p)
            return tiendas, prendas
        except Exception as e:
            print(f"[ERROR DE BASE DE DATOS] No se pudieron cargar los catálogos auxiliares: {e}")
            return [], []

    def cargar_lista(self):
        try:
            rows = self.model.get_all()
            print("\n--- INVENTARIO POR TIENDA ---")
            if not rows:
                print("No hay registros de inventario.")
                return rows
            for r in rows:
                print(r)
            return rows
        except Exception as e:
            print(f"[ERROR DE BASE DE DATOS] {e}")
            return []

    def _leer_datos_formulario(self, solo_clave=False, incluir_catalogos=False):
        if self.view and hasattr(self.view, "get_form_data"):
            return self.view.get_form_data()

        if solo_clave:
            return {
                "codigo_tienda": input("Código de tienda: ").strip().upper(),
                "codigo_prenda": input("Código de prenda: ").strip().upper(),
                "talla": input("Talla: ").strip(),
                "color": input("Color: ").strip(),
            }

        if incluir_catalogos:
            self.cargar_catalogos()

        return {
            "codigo_tienda": input("Código de tienda: ").strip().upper(),
            "codigo_prenda": input("Código de prenda: ").strip().upper(),
            "talla": input("Talla: ").strip(),
            "color": input("Color: ").strip(),
            "cantidad_disponible": input("Cantidad disponible [0]: ").strip() or "0",
            "ubicacion_tienda": input("Ubicación en tienda (opcional): ").strip(),
            "precio_actual": input("Precio actual [0]: ").strip() or "0",
            "fecha_ultima_reposicion": input("Fecha última reposición (AAAA-MM-DD, opcional): ").strip(),
        }

    def _validar_y_parsear_formulario(self, incluir_catalogos=False):
        data = self._leer_datos_formulario(incluir_catalogos=incluir_catalogos)
        codigo_tienda = (data.get("codigo_tienda") or "").strip().upper()
        codigo_prenda = (data.get("codigo_prenda") or "").strip().upper()
        talla = (data.get("talla") or "").strip()
        color = (data.get("color") or "").strip()

        if (
            not validate_required(codigo_tienda)
            or not validate_required(codigo_prenda)
            or not validate_required(talla)
            or not validate_required(color)
        ):
            raise ValidationError("La tienda, la prenda, la talla y el color son obligatorios.")

        if len(codigo_tienda) > 20 or len(codigo_prenda) > 20:
            raise ValidationError("Los códigos de tienda y prenda no pueden superar los 20 caracteres.")

        ok_cant, cantidad = validate_numeric(data.get("cantidad_disponible") or "0")
        ok_prec, precio = validate_numeric(data.get("precio_actual") or "0")

        if not ok_cant or not ok_prec:
            raise ValidationError("La cantidad disponible y el precio actual deben ser valores numéricos.")

        if int(cantidad) < 0 or float(precio) < 0:
            raise ValidationError("Los valores numéricos no pueden ser negativos.")

        ubicacion = (data.get("ubicacion_tienda") or "").strip()

        raw_fecha = str(data.get("fecha_ultima_reposicion") or "").strip()
        fecha_reposicion = None
        if raw_fecha:
            try:
                datetime.strptime(raw_fecha, "%Y-%m-%d")
                fecha_reposicion = raw_fecha
            except ValueError:
                raise ValidationError("La fecha de reposición debe tener formato AAAA-MM-DD (ej. 2026-09-20).")

        return (
            codigo_tienda,
            codigo_prenda,
            talla,
            color,
            int(cantidad),
            ubicacion,
            float(precio),
            fecha_reposicion,
        )

    def guardar(self):
        try:
            params = self._validar_y_parsear_formulario(incluir_catalogos=True)
            self.model.insert(*params)
            print("[ÉXITO] Inventario registrado correctamente.")
            self.limpiar()
            self.cargar_lista()
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def actualizar(self):
        try:
            params = self._validar_y_parsear_formulario(incluir_catalogos=False)
            self.model.update(*params)
            print("[ÉXITO] Inventario actualizado correctamente.")
            self.limpiar()
            self.cargar_lista()
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def eliminar(self):
        try:
            data = self._leer_datos_formulario(solo_clave=True)
            codigo_tienda = (data.get("codigo_tienda") or "").strip().upper()
            codigo_prenda = (data.get("codigo_prenda") or "").strip().upper()
            talla = (data.get("talla") or "").strip()
            color = (data.get("color") or "").strip()

            if not all([codigo_tienda, codigo_prenda, talla, color]):
                raise ValidationError("Ingrese tienda, prenda, talla y color para eliminar el registro.")

            confirmar = input(
                f"¿Confirma eliminar el registro de '{codigo_prenda}' ({talla}/{color}) en tienda '{codigo_tienda}'? (s/n): "
            ).strip().lower()
            if confirmar not in ("s", "si", "sí"):
                print("[INFO] Operación cancelada.")
                return

            self.model.delete(codigo_tienda, codigo_prenda, talla, color)
            print("[ÉXITO] Registro de inventario eliminado correctamente.")
            self.limpiar()
            self.cargar_lista()
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def buscar(self):
        try:
            criterio = input("Ingrese criterio de búsqueda (tienda, prenda, talla o color, vacío para listar todo): ").strip()
            if not criterio:
                self.cargar_lista()
                return

            rows = self.model.search_by_text(criterio) if hasattr(self.model, "search_by_text") else self.model.get_all()
            print(f"\n--- RESULTADOS DE BÚSQUEDA ('{criterio}') ---")
            if not rows:
                print("No se encontraron registros de inventario.")
                return
            for r in rows:
                print(r)
        except Exception as e:
            print(f"[ERROR] {e}")

    def limpiar(self):
        if self.view and hasattr(self.view, "clear_form"):
            self.view.clear_form()
