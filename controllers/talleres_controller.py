"""
controllers/talleres_controller.py
──────────────────────────────────
Controlador de consola para Talleres: gestiona validaciones y comunicación con TalleresModel.
"""

from models.talleres_model import TalleresModel
from utils.exceptions import ValidationError
from utils.validators import validate_required, validate_numeric


class TalleresController:

    def __init__(self, db, view=None):
        self.db = db
        self.view = view
        self.model = TalleresModel(db)

    def cargar_lista(self):
        try:
            rows = self.model.get_all()
            print("\n--- LISTADO DE TALLERES ---")
            if not rows:
                print("No hay talleres registrados.")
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
            return {"codigo_taller": input("Código taller: ").strip()}

        return {
            "codigo_taller": input("Código taller: ").strip(),
            "nombre": input("Nombre: ").strip(),
            "direccion": input("Dirección: ").strip(),
            "telefono": input("Teléfono: ").strip(),
            "correo_electronico": input("Correo electrónico: ").strip(),
            "contacto_principal": input("Contacto principal: ").strip(),
            "especialidad": input("Especialidad: ").strip(),
            "capacidad_produccion": input("Capacidad de producción [0]: ").strip() or "0",
            "calidad_habitual": input("Calidad habitual: ").strip(),
            "condiciones_contractuales": input("Condiciones contractuales: ").strip(),
        }

    def _validar_y_parsear(self):
        data = self._leer_datos_formulario()
        codigo = (data.get("codigo_taller") or "").strip().upper()
        nombre = (data.get("nombre") or "").strip()

        if not validate_required(codigo) or not validate_required(nombre):
            raise ValidationError("El código y el nombre del taller son obligatorios.")

        if len(codigo) > 20:
            raise ValidationError("El código del taller no puede superar los 20 caracteres.")

        direccion = (data.get("direccion") or "").strip()
        telefono = (data.get("telefono") or "").strip()
        correo = (data.get("correo_electronico") or "").strip()
        contacto = (data.get("contacto_principal") or "").strip()
        especialidad = (data.get("especialidad") or "").strip()
        calidad = (data.get("calidad_habitual") or "").strip()
        condiciones = (data.get("condiciones_contractuales") or "").strip()

        if correo and ("@" not in correo or "." not in correo):
            raise ValidationError("Ingrese un correo electrónico válido.")

        ok_cap, capacidad = validate_numeric(data.get("capacidad_produccion") or "0")
        if not ok_cap or int(capacidad) < 0:
            raise ValidationError("La capacidad de producción debe ser un número entero positivo o cero.")

        return (
            codigo,
            nombre,
            direccion,
            telefono,
            correo,
            contacto,
            especialidad,
            int(capacidad),
            calidad,
            condiciones,
        )

    def guardar(self):
        try:
            params = self._validar_y_parsear()
            self.model.insert(*params)
            print("[ÉXITO] Taller registrado correctamente.")
            self.limpiar()
            self.cargar_lista()
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def actualizar(self):
        try:
            params = self._validar_y_parsear()
            self.model.update(*params)
            print("[ÉXITO] Taller actualizado correctamente.")
            self.limpiar()
            self.cargar_lista()
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def eliminar(self):
        try:
            data = self._leer_datos_formulario(solo_codigo=True)
            codigo = (data.get("codigo_taller") or "").strip().upper()
            if not codigo:
                raise ValidationError("Ingrese el código del taller a eliminar.")

            confirmar = input(f"¿Confirma eliminar el taller '{codigo}'? (s/n): ").strip().lower()
            if confirmar not in ("s", "si", "sí"):
                print("[INFO] Operación cancelada.")
                return

            self.model.delete(codigo)
            print("[ÉXITO] Taller eliminado correctamente.")
            self.limpiar()
            self.cargar_lista()
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def buscar(self):
        try:
            data = self._leer_datos_formulario(solo_codigo=True)
            criterio = (data.get("codigo_taller") or "").strip()
            if not criterio:
                self.cargar_lista()
                return

            rows = self.model.search(criterio) if hasattr(self.model, "search") else self.model.get_all()
            print(f"\n--- RESULTADOS DE BÚSQUEDA ('{criterio}') ---")
            if not rows:
                print("No se encontraron talleres.")
                return
            for r in rows:
                print(r)
        except Exception as e:
            print(f"[ERROR] {e}")

    def limpiar(self):
        if self.view and hasattr(self.view, "clear_form"):
            self.view.clear_form()
