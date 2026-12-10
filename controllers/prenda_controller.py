"""
controllers/prenda_controller.py
────────────────────────────────
Controlador de consola para Prendas con soporte de ruta de imagen.
"""

from models.prenda_model import PrendaModel
from utils.exceptions import ValidationError


class PrendaController:

    def __init__(self, db, view=None):
        self.db = db
        self.view = view
        self.model = PrendaModel(db)

    def cargar_lista(self):
        try:
            rows = self.model.get_all()
            print("\n--- LISTADO DE PRENDAS ---")
            if not rows:
                print("No hay prendas registradas.")
                return rows
            for r in rows:
                print(r)
            return rows
        except Exception as e:
            print(f"[ERROR DE BASE DE DATOS] {e}")
            return []

    def _leer_datos_formulario(self, solo_codigo=False):
        if self.view and hasattr(self.view, "get_form_data"):
            return self.view.get_form_data()

        if solo_codigo:
            return {"codigo_prenda": input("Código de prenda: ").strip()}

        return {
            "codigo_prenda": input("Código prenda: ").strip(),
            "nombre": input("Nombre: ").strip(),
            "categoria": input("Categoría: ").strip(),
            "linea": input("Línea (opcional): ").strip(),
            "temporada": input("Temporada (opcional): ").strip(),
            "descripcion": input("Descripción (opcional): ").strip(),
            "precio_venta_sugerido": input("Precio venta sugerido [0]: ").strip() or "0",
            "id_disenador": input("ID diseñador (opcional): ").strip(),
            "imagen": input("Ruta o nombre de imagen (opcional): ").strip(),
        }

    def guardar(self):
        try:
            data = self._leer_datos_formulario()
            codigo = (data.get("codigo_prenda") or "").strip()
            nombre = (data.get("nombre") or "").strip()
            categoria = (data.get("categoria") or "").strip()

            if not codigo or not nombre or not categoria:
                raise ValidationError("El código, nombre y categoría de la prenda son obligatorios.")

            linea = (data.get("linea") or "").strip()
            temporada = (data.get("temporada") or "").strip()
            descripcion = (data.get("descripcion") or "").strip()
            precio = float(data.get("precio_venta_sugerido") or 0)

            raw_disenador = str(data.get("id_disenador") or "").strip()
            id_disenador = int(raw_disenador) if raw_disenador else None

            imagen = (data.get("imagen") or "").strip()

            self.model.insert(codigo, nombre, categoria, linea, temporada, descripcion, precio, id_disenador, imagen)
            print("[ÉXITO] Prenda guardada correctamente.")
            self.limpiar()
            self.cargar_lista()

        except ValueError:
            print("[ERROR DE VALIDACIÓN] Revise que el precio y el ID del diseñador sean numéricos.")
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def actualizar(self):
        try:
            data = self._leer_datos_formulario()
            codigo = (data.get("codigo_prenda") or "").strip()
            if not codigo:
                raise ValidationError("Ingrese un código de prenda para actualizar.")

            nombre = (data.get("nombre") or "").strip()
            categoria = (data.get("categoria") or "").strip()
            linea = (data.get("linea") or "").strip()
            temporada = (data.get("temporada") or "").strip()
            descripcion = (data.get("descripcion") or "").strip()
            precio = float(data.get("precio_venta_sugerido") or 0)

            raw_disenador = str(data.get("id_disenador") or "").strip()
            id_disenador = int(raw_disenador) if raw_disenador else None

            imagen = (data.get("imagen") or "").strip()

            self.model.update(codigo, nombre, categoria, linea, temporada, descripcion, precio, id_disenador, imagen)
            print("[ÉXITO] Prenda actualizada correctamente.")
            self.limpiar()
            self.cargar_lista()

        except ValueError:
            print("[ERROR DE VALIDACIÓN] Revise que el precio y el ID del diseñador sean numéricos.")
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def eliminar(self):
        try:
            data = self._leer_datos_formulario(solo_codigo=True)
            codigo = (data.get("codigo_prenda") or "").strip()
            if not codigo:
                raise ValidationError("Ingrese un código de prenda para eliminar.")

            confirmar = input(f"¿Confirma eliminar la prenda '{codigo}'? (s/n): ").strip().lower()
            if confirmar not in ("s", "si", "sí"):
                print("[INFO] Operación cancelada.")
                return

            self.model.delete(codigo)
            print("[ÉXITO] Prenda eliminada correctamente.")
            self.limpiar()
            self.cargar_lista()

        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def buscar(self):
        try:
            data = self._leer_datos_formulario(solo_codigo=True)
            criterio = (data.get("codigo_prenda") or "").strip()
            if not criterio:
                self.cargar_lista()
                return

            rows = self.model.search(criterio) if hasattr(self.model, "search") else self.model.get_all()
            print(f"\n--- RESULTADOS DE BÚSQUEDA ('{criterio}') ---")
            if not rows:
                print("No se encontraron prendas.")
                return
            for r in rows:
                print(r)
        except Exception as e:
            print(f"[ERROR] {e}")

    def limpiar(self):
        if self.view and hasattr(self.view, "clear_form"):
            self.view.clear_form()
