"""
controllers/tiendas_controller.py
─────────────────────────────────
Controlador de consola para Tiendas: gestiona la lógica y la interacción con el modelo.
"""

from datetime import datetime
from models.tiendas_model import TiendasModel
from utils.exceptions import ValidationError
from utils.validators import validate_required, validate_numeric


class TiendasController:

    def __init__(self, db, view=None):
        self.db = db
        self.view = view
        self.model = TiendasModel(db)

    def cargar_lista(self):
        try:
            rows = self.model.get_all()
            print("\n--- LISTADO DE TIENDAS ---")
            if not rows:
                print("No hay tiendas registradas.")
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
            return {"codigo_tienda": input("Código tienda: ").strip()}

        return {
            "codigo_tienda": input("Código tienda: ").strip(),
            "nombre": input("Nombre: ").strip(),
            "ubicacion": input("Ubicación: ").strip(),
            "tamano_m2": input("Tamaño m2 [0]: ").strip() or "0",
            "fecha_apertura": input("Fecha apertura (AAAA-MM-DD, opcional): ").strip(),
            "horario": input("Horario: ").strip(),
            "responsable": input("Responsable: ").strip(),
            "numero_empleados": input("Número de empleados [0]: ").strip() or "0",
            "ventas_promedio_mensuales": input("Ventas promedio mensuales [0]: ").strip() or "0",
            "capacidad_almacenamiento": input("Capacidad almacenamiento [0]: ").strip() or "0",
        }

    def _validar_y_parsear_formulario(self):
        data = self._leer_datos_formulario()
        codigo = (data.get("codigo_tienda") or "").strip().upper()
        nombre = (data.get("nombre") or "").strip()

        if not validate_required(codigo) or not validate_required(nombre):
            raise ValidationError("El código y el nombre de la tienda son obligatorios.")

        if len(codigo) > 20:
            raise ValidationError("El código de tienda no puede superar los 20 caracteres.")

        ubicacion = (data.get("ubicacion") or "").strip()
        horario = (data.get("horario") or "").strip()
        responsable = (data.get("responsable") or "").strip()

        raw_fecha = str(data.get("fecha_apertura") or "").strip()
        fecha_apertura = None
        if raw_fecha:
            try:
                datetime.strptime(raw_fecha, "%Y-%m-%d")
                fecha_apertura = raw_fecha
            except ValueError:
                raise ValidationError("La fecha de apertura debe tener formato AAAA-MM-DD (ej. 2026-05-15).")

        ok_tam, tamano = validate_numeric(data.get("tamano_m2") or "0")
        ok_emp, empleados = validate_numeric(data.get("numero_empleados") or "0")
        ok_ven, ventas = validate_numeric(data.get("ventas_promedio_mensuales") or "0")
        ok_cap, capacidad = validate_numeric(data.get("capacidad_almacenamiento") or "0")

        if not all([ok_tam, ok_emp, ok_ven, ok_cap]):
            raise ValidationError("Tamaño, Empleados, Ventas Promedio y Capacidad deben ser valores numéricos.")

        if tamano < 0 or int(empleados) < 0 or ventas < 0 or int(capacidad) < 0:
            raise ValidationError("Los valores numéricos no pueden ser negativos.")

        return (
            codigo,
            nombre,
            ubicacion,
            float(tamano),
            fecha_apertura,
            horario,
            responsable,
            int(empleados),
            float(ventas),
            int(capacidad),
        )

    def guardar(self):
        try:
            params = self._validar_y_parsear_formulario()
            self.model.insert(*params)
            print("[ÉXITO] Tienda registrada correctamente.")
            self.limpiar()
            self.cargar_lista()
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def actualizar(self):
        try:
            params = self._validar_y_parsear_formulario()
            self.model.update(*params)
            print("[ÉXITO] Tienda actualizada correctamente.")
            self.limpiar()
            self.cargar_lista()
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def eliminar(self):
        try:
            data = self._leer_datos_formulario(solo_codigo=True)
            codigo = (data.get("codigo_tienda") or "").strip().upper()
            if not codigo:
                raise ValidationError("Ingrese el código de la tienda a eliminar.")

            confirmar = input(f"¿Confirma eliminar la tienda '{codigo}'? (s/n): ").strip().lower()
            if confirmar not in ("s", "si", "sí"):
                print("[INFO] Operación cancelada.")
                return

            self.model.delete(codigo)
            print("[ÉXITO] Tienda eliminada correctamente.")
            self.limpiar()
            self.cargar_lista()
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def buscar(self):
        try:
            data = self._leer_datos_formulario(solo_codigo=True)
            criterio = (data.get("codigo_tienda") or "").strip()
            if not criterio:
                self.cargar_lista()
                return

            rows = self.model.search(criterio) if hasattr(self.model, "search") else self.model.get_all()
            print(f"\n--- RESULTADOS DE BÚSQUEDA ('{criterio}') ---")
            if not rows:
                print("No se encontraron tiendas.")
                return
            for r in rows:
                print(r)
        except Exception as e:
            print(f"[ERROR] {e}")

    def limpiar(self):
        if self.view and hasattr(self.view, "clear_form"):
            self.view.clear_form()
