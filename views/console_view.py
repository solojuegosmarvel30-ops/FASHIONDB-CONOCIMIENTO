"""
controllers/console_controller.py
─────────────────────────────────
Controlador de consola: coordina ConsoleView con DisenadorModel.
"""

from views.console_view import ConsoleView
from models.disenador_model import DisenadorModel
from utils.exceptions import ValidationError


class ConsoleController:

    def __init__(self, db):
        self.model = DisenadorModel(db)
        self.view = ConsoleView()

    def ejecutar(self):
        while True:
            opcion = self.view.mostrar_menu()

            if opcion == "1":
                self.listar()
            elif opcion == "2":
                self.buscar_por_id()
            elif opcion == "3":
                self.buscar_por_texto()
            elif opcion == "4":
                self.crear()
            elif opcion == "5":
                self.actualizar()
            elif opcion == "6":
                self.eliminar()
            elif opcion == "0":
                self.view.mostrar_mensaje("Saliendo del sistema de consola. ¡Hasta luego!")
                break
            else:
                self.view.mostrar_error("Opción no válida. Intente de nuevo.")

    def listar(self):
        try:
            resultados = self.model.get_all()
            self.view.mostrar_lista(resultados)
        except Exception as e:
            self.view.mostrar_error(str(e))

    def buscar_por_id(self):
        try:
            raw_id = self.view.solicitar_id("buscar")
            if not raw_id.isdigit():
                raise ValidationError("El ID debe ser un número entero.")

            resultado = self.model.get_by_id(int(raw_id))
            self.view.mostrar_lista(resultado)
        except ValidationError as ve:
            self.view.mostrar_error(str(ve))
        except Exception as e:
            self.view.mostrar_error(str(e))

    def buscar_por_texto(self):
        try:
            texto = self.view.solicitar_texto_busqueda()
            if not texto:
                raise ValidationError("El texto de búsqueda no puede estar vacío.")

            resultados = self.model.search_by_text(texto)
            self.view.mostrar_lista(resultados)
        except ValidationError as ve:
            self.view.mostrar_error(str(ve))
        except Exception as e:
            self.view.mostrar_error(str(e))

    def crear(self):
        try:
            datos = self.view.solicitar_datos_disenador()

            nombres = (datos.get("nombres") or "").strip()
            apellidos = (datos.get("apellidos") or "").strip()
            especialidad = (datos.get("especialidad") or "").strip()
            anos_exp_str = str(datos.get("anos_experiencia") or "").strip()

            if not nombres or not apellidos or not especialidad:
                raise ValidationError("Todos los campos de texto son obligatorios.")

            if not anos_exp_str.isdigit():
                raise ValidationError("Los años de experiencia deben ser numéricos.")

            self.model.insert(nombres, apellidos, especialidad, int(anos_exp_str))
            self.view.mostrar_mensaje("Diseñador registrado exitosamente.")
        except ValidationError as ve:
            self.view.mostrar_error(str(ve))
        except Exception as e:
            self.view.mostrar_error(str(e))

    def actualizar(self):
        try:
            id_str = self.view.solicitar_id("actualizar")
            if not id_str.isdigit():
                raise ValidationError("El ID debe ser un número válido.")

            id_disenador = int(id_str)

            actual = self.model.get_by_id(id_disenador)
            if not actual:
                raise ValidationError("No existe un diseñador registrado con ese ID.")

            reg = actual[0]

            datos_actuales = {
                "nombres": reg[1],
                "apellidos": reg[2],
                "especialidad": reg[3],
                "anos_experiencia": reg[4],
            }

            nuevos_datos = self.view.solicitar_datos_disenador(datos_actuales)

            nombres = (nuevos_datos.get("nombres") or "").strip() or reg[1]
            apellidos = (nuevos_datos.get("apellidos") or "").strip() or reg[2]
            especialidad = (nuevos_datos.get("especialidad") or "").strip() or reg[3]

            anos_exp_raw = str(nuevos_datos.get("anos_experiencia") or "").strip()
            anos_exp = int(anos_exp_raw) if anos_exp_raw.isdigit() else reg[4]

            self.model.update(id_disenador, nombres, apellidos, especialidad, anos_exp)
            self.view.mostrar_mensaje("Diseñador actualizado exitosamente.")
        except ValidationError as ve:
            self.view.mostrar_error(str(ve))
        except Exception as e:
            self.view.mostrar_error(str(e))

    def eliminar(self):
        try:
            raw_id = self.view.solicitar_id("eliminar")
            if not raw_id.isdigit():
                raise ValidationError("El ID debe ser un número entero.")

            id_disenador = int(raw_id)

            if self.view.confirmar_accion(f"¿Está seguro de eliminar al diseñador con ID {id_disenador}?"):
                self.model.delete(id_disenador)
                self.view.mostrar_mensaje("Diseñador eliminado exitosamente.")
            else:
                self.view.mostrar_mensaje("Operación cancelada.")
        except ValidationError as ve:
            self.view.mostrar_error(str(ve))
        except Exception as e:
            self.view.mostrar_error(str(e))
