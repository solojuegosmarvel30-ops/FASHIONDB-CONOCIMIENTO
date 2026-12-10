"""
controllers/material_controller.py
──────────────────────────────────
Controlador de consola para Materiales.
"""

from models.material_model import MaterialModel
from utils.exceptions import ValidationError


class MaterialController:

    def __init__(self, db, view=None):
        self.db = db
        self.view = view
        self.model = MaterialModel(db)

    def cargar_lista(self):
        try:
            rows = self.model.get_all()
            print("\n--- LISTADO DE MATERIALES ---")
            if not rows:
                print("No hay materiales registrados.")
                return rows
            for r in rows:
                print(r)
            return rows
        except Exception as e:
            print(f"[ERROR DE BASE DE DATOS] {e}")
            return []

    def _leer_datos_formulario(self, solo_busqueda=False):
        if self.view and hasattr(self.view, "get_form_data"):
            return self.view.get_form_data()

        if solo_busqueda:
            return {
                "codigo_material": input("Código material (opcional): ").strip(),
                "nombre": input("Nombre a buscar (opcional): ").strip(),
                "tipo": input("Tipo a buscar (opcional): ").strip(),
            }

        return {
            "codigo_material": input("Código material: ").strip(),
            "nombre": input("Nombre: ").strip(),
            "tipo": input("Tipo: ").strip(),
            "descripcion": input("Descripción: ").strip(),
            "composicion": input("Composición: ").strip(),
            "stock_minimo": input("Stock mínimo [0]: ").strip() or "0",
        }

    def guardar(self):
        try:
            data = self._leer_datos_formulario()
            codigo = (data.get("codigo_material") or "").strip()
            nombre = (data.get("nombre") or "").strip()
            tipo = (data.get("tipo") or "").strip()

            if not codigo or not nombre or not tipo:
                raise ValidationError("El código, nombre y tipo del material son obligatorios.")

            descripcion = data.get("descripcion", "")
            composicion = data.get("composicion", "")
            stock = int(data.get("stock_minimo") or 0)

            origen = ""
            proveedor = ""
            unidad = "Unidad"
            precio = 0.0
            tiempo = 0

            self.model.insert(codigo, tipo, nombre, descripcion, composicion, origen, proveedor, unidad, precio, tiempo, stock)
            print("[ÉXITO] Material guardado correctamente.")
            self.limpiar()
            self.cargar_lista()

        except ValueError:
            print("[ERROR DE VALIDACIÓN] El stock debe ser un número entero válido.")
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def actualizar(self):
        try:
            data = self._leer_datos_formulario()
            codigo = (data.get("codigo_material") or "").strip()
            if not codigo:
                raise ValidationError("Ingrese un código de material para actualizar.")

            nombre = (data.get("nombre") or "").strip()
            tipo = (data.get("tipo") or "").strip()
            descripcion = data.get("descripcion", "")
            composicion = data.get("composicion", "")
            stock = int(data.get("stock_minimo") or 0)

            origen = ""
            proveedor = ""
            unidad = "Unidad"
            precio = 0.0
            tiempo = 0

            self.model.update(codigo, tipo, nombre, descripcion, composicion, origen, proveedor, unidad, precio, tiempo, stock)
            print("[ÉXITO] Material actualizado correctamente.")
            self.limpiar()
            self.cargar_lista()

        except ValueError:
            print("[ERROR DE VALIDACIÓN] El stock debe ser un número entero válido.")
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def eliminar(self):
        try:
            codigo = input("Ingrese el código del material a eliminar: ").strip()
            if not codigo:
                raise ValidationError("Ingrese el código del material a eliminar.")

            confirmar = input(f"¿Está seguro de eliminar el material con código {codigo}? (s/n): ").strip().lower()
            if confirmar not in ("s", "si", "sí"):
                print("Operación cancelada.")
                return

            self.model.delete(codigo)
            print("[ÉXITO] Material eliminado correctamente.")
            self.limpiar()
            self.cargar_lista()

        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def buscar(self):
        try:
            data = self._leer_datos_formulario(solo_busqueda=True)
            codigo = (data.get("codigo_material") or "").strip()
            texto = (data.get("nombre") or "").strip() or (data.get("tipo") or "").strip()

            if codigo:
                rows = self.model.get_by_id(codigo)
            elif texto:
                rows = self.model.search_by_text(texto)
            else:
                self.cargar_lista()
                return

            if not rows:
                print("[BÚSQUEDA] No se encontraron coincidencias.")
            else:
                print("\n--- RESULTADOS DE BÚSQUEDA ---")
                for r in rows:
                    print(r)

        except Exception as e:
            print(f"[ERROR] {e}")

    def limpiar(self):
        if self.view and hasattr(self.view, "clear_form"):
            self.view.clear_form()
