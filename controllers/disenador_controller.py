"""
controllers/disenador_controller.py
───────────────────────────────────
Controlador de consola para Diseñadores, integrado con la entidad POO,
validaciones, imagen y trazabilidad de auditoría por rol/usuario.
"""

from models.disenador_model import DisenadorModel
from models.auth_model import AuthModel
from models.entities import Disenador
from utils.exceptions import ValidationError, DatabaseOperationError


class DisenadorController:

    def __init__(self, db, view=None, nombre_usuario="Sistema", rol_usuario="DISENADOR"):
        self.db = db
        self.view = view
        self.nombre_usuario = nombre_usuario
        self.rol_usuario = rol_usuario
        self.auth_model = AuthModel(db)
        self.model = DisenadorModel(db)

    def cargar_lista(self):
        try:
            rows = self.model.get_all()
            print("\n--- LISTADO DE DISEÑADORES ---")
            if not rows:
                print("No hay diseñadores registrados.")
                return []
            for r in rows:
                print(r)
            return rows
        except Exception as e:
            print(f"[ERROR DE BASE DE DATOS] {e}")
            return []

    def _leer_datos_formulario(self, incluir_id=False):
        if self.view and hasattr(self.view, "get_form_data"):
            return self.view.get_form_data()

        data = {}
        if incluir_id:
            data["id_disenador"] = input("ID diseñador: ").strip()

        data["nombres"] = input("Nombres: ").strip()
        data["apellidos"] = input("Apellidos: ").strip()
        data["especialidad"] = input("Especialidad: ").strip()
        data["anos_experiencia"] = input("Años de experiencia [0]: ").strip() or "0"
        data["imagen"] = input("Ruta/URL de imagen (opcional): ").strip()
        return data

    def guardar(self):
        try:
            data = self._leer_datos_formulario(incluir_id=False)
            nuevo = Disenador(
                nombres=data.get("nombres"),
                apellidos=data.get("apellidos"),
                especialidad=data.get("especialidad"),
                anos_experiencia=data.get("anos_experiencia"),
                imagen=data.get("imagen"),
            )

            self.model.insert(
                nuevo.nombres,
                nuevo.apellidos,
                nuevo.especialidad,
                nuevo.anos_experiencia,
                nuevo.imagen,
            )

            self.auth_model.registrar_log(
                usuario=self.nombre_usuario,
                modulo="DISENO",
                accion="CREAR_DISENADOR",
                detalle=f"El usuario {self.nombre_usuario} (Rol: {self.rol_usuario}) registró al nuevo diseñador: {nuevo.nombres} {nuevo.apellidos}",
            )

            print("[ÉXITO] Diseñador guardado correctamente y registrado en auditoría.")
            self.limpiar()
            self.cargar_lista()

        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except DatabaseOperationError as dbe:
            print(f"[ERROR DE BASE DE DATOS] {dbe}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def actualizar(self):
        try:
            data = self._leer_datos_formulario(incluir_id=True)
            raw_id = str(data.get("id_disenador") or "").strip()
            if not raw_id:
                raise ValidationError("Ingrese un ID de diseñador para actualizar.")

            disenador_act = Disenador(
                id_disenador=int(raw_id),
                nombres=data.get("nombres"),
                apellidos=data.get("apellidos"),
                especialidad=data.get("especialidad"),
                anos_experiencia=data.get("anos_experiencia"),
                imagen=data.get("imagen"),
            )

            self.model.update(
                disenador_act.id_disenador,
                disenador_act.nombres,
                disenador_act.apellidos,
                disenador_act.especialidad,
                disenador_act.anos_experiencia,
                disenador_act.imagen,
            )

            self.auth_model.registrar_log(
                usuario=self.nombre_usuario,
                modulo="DISENO",
                accion="MODIFICAR_DISENADOR",
                detalle=f"El usuario {self.nombre_usuario} (Rol: {self.rol_usuario}) actualizó los datos del diseñador ID {disenador_act.id_disenador} ({disenador_act.nombres} {disenador_act.apellidos})",
            )

            print("[ÉXITO] Diseñador actualizado correctamente y registrado en auditoría.")
            self.limpiar()
            self.cargar_lista()

        except ValueError:
            print("[ERROR DE VALIDACIÓN] El ID debe ser un número entero.")
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except DatabaseOperationError as dbe:
            print(f"[ERROR DE BASE DE DATOS] {dbe}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def quitar_foto(self):
        try:
            raw_id = input("Ingrese el ID del diseñador para quitar la fotografía: ").strip()
            if not raw_id:
                print("[AVISO] Ingrese un ID de diseñador.")
                return

            id_disenador = int(raw_id)
            confirmar = input("¿Está seguro de quitar la fotografía de este diseñador? (s/n): ").strip().lower()
            if confirmar not in ("s", "si", "sí"):
                print("Operación cancelada.")
                return

            rows = self.model.get_by_id(id_disenador)
            if not rows:
                print(f"[AVISO] No se encontró un diseñador con ID {id_disenador}.")
                return

            row = rows[0]
            self.model.update(id_disenador, row[1], row[2], row[3], row[4], "")

            self.auth_model.registrar_log(
                usuario=self.nombre_usuario,
                modulo="DISENO",
                accion="QUITAR_FOTO_DISENADOR",
                detalle=f"El usuario {self.nombre_usuario} (Rol: {self.rol_usuario}) eliminó la fotografía del diseñador ID {id_disenador}",
            )

            print("[ÉXITO] Fotografía eliminada y registrada en auditoría.")
            self.cargar_lista()

        except ValueError:
            print("[ERROR DE VALIDACIÓN] El ID debe ser un número entero.")
        except Exception as e:
            print(f"[ERROR] No se pudo quitar la foto:\n{e}")

    def eliminar(self):
        try:
            raw_id = input("Ingrese el ID del diseñador a eliminar: ").strip()
            if not raw_id:
                raise ValidationError("Ingrese el ID del diseñador a eliminar.")

            id_disenador = int(raw_id)
            confirmar = input(
                f"¿Está seguro de eliminar al diseñador con ID {id_disenador}? (s/n): "
            ).strip().lower()
            if confirmar not in ("s", "si", "sí"):
                print("Operación cancelada.")
                return

            self.model.delete(id_disenador)

            self.auth_model.registrar_log(
                usuario=self.nombre_usuario,
                modulo="DISENO",
                accion="ELIMINAR_DISENADOR",
                detalle=f"El usuario {self.nombre_usuario} (Rol: {self.rol_usuario}) eliminó al diseñador con ID {id_disenador}",
            )

            print("[ÉXITO] Diseñador eliminado y registrado en auditoría.")
            self.limpiar()
            self.cargar_lista()

        except ValueError:
            print("[ERROR DE VALIDACIÓN] El ID debe ser un número entero.")
        except ValidationError as ve:
            print(f"[ERROR DE VALIDACIÓN] {ve}")
        except DatabaseOperationError as dbe:
            print(f"[ERROR DE BASE DE DATOS] {dbe}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def buscar(self):
        try:
            raw_id = input("ID de diseñador (opcional): ").strip()
            texto = "" if raw_id else input("Nombre, apellido o especialidad a buscar (opcional): ").strip()

            if raw_id:
                rows = self.model.get_by_id(int(raw_id))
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

        except ValueError:
            print("[ERROR DE VALIDACIÓN] El ID debe ser un número entero.")
        except Exception as e:
            print(f"[ERROR] {e}")

    def limpiar(self):
        if self.view and hasattr(self.view, "clear_form"):
            self.view.clear_form()

    def menu_consola(self):
        while True:
            print("\n=== MÓDULO DE DISEÑADORES (CONSOLA) ===")
            print("1. Listar diseñadores")
            print("2. Buscar diseñador")
            print("3. Registrar diseñador")
            print("4. Actualizar diseñador")
            print("5. Quitar fotografía")
            print("6. Eliminar diseñador")
            print("0. Volver")
            op = input("Opción: ").strip()

            if op == "1":
                self.cargar_lista()
            elif op == "2":
                self.buscar()
            elif op == "3":
                self.guardar()
            elif op == "4":
                self.actualizar()
            elif op == "5":
                self.quitar_foto()
            elif op == "6":
                self.eliminar()
            elif op == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
