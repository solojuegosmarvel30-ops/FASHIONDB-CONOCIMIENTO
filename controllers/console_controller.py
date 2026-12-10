"""
controllers/console_controller.py
─────────────────────────────────
Controlador que conecta la consola con el modelo DisenadorModel y aplica las reglas de negocio.
"""

from models.disenador_model import DisenadorModel
from models.entities import Disenador
from utils.exceptions import ValidationError, DatabaseOperationError


class ConsoleController:

    def __init__(self, db, view=None):
        self.db = db
        self.model = DisenadorModel(db)
        self.view = view

    def ejecutar(self):
        while True:
            print("\n=== DISEÑADORES (CONSOLA) ===")
            print("1. Listar diseñadores")
            print("2. Buscar por ID")
            print("3. Buscar por texto")
            print("4. Registrar diseñador")
            print("5. Actualizar diseñador")
            print("6. Eliminar diseñador")
            print("0. Salir")
            opcion = input("Seleccione una opción: ").strip()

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
                print("Saliendo de la consola...")
                break
            else:
                print("[ERROR] Opción inválida. Intente de nuevo.")

    def _solicitar_datos_disenador(self):
        return {
            "nombres": input("Nombres: ").strip(),
            "apellidos": input("Apellidos: ").strip(),
            "especialidad": input("Especialidad: ").strip(),
            "anos_experiencia": input("Años de experiencia [0]: ").strip() or "0",
        }

    def listar(self):
        try:
            success, rows = self.model.get_all()
            if not success:
                raise DatabaseOperationError(rows)

            disenadores = [
                Disenador(
                    id_disenador=row[0],
                    nombres=row[1],
                    apellidos=row[2],
                    especialidad=row[3],
                    anos_experiencia=row[4],
                )
                for row in rows
            ]

            print("\n--- LISTADO DE DISEÑADORES ---")
            if not disenadores:
                print("No hay diseñadores registrados.")
                return
            for d in disenadores:
                print(d)
        except Exception as e:
            print(f"[ERROR] {e}")

    def buscar_por_id(self):
        try:
            raw_id = input("Ingrese el ID a buscar: ").strip()
            id_disenador = int(raw_id)

            success, rows = self.model.get_by_id(id_disenador)
            if not success:
                raise DatabaseOperationError(rows)

            if not rows:
                print(f"No se encontró un diseñador con el ID {id_disenador}.")
                return

            row = rows[0]
            d = Disenador(
                id_disenador=row[0],
                nombres=row[1],
                apellidos=row[2],
                especialidad=row[3],
                anos_experiencia=row[4],
            )
            print(f"\nEncontrado:\n{d}")
        except ValueError:
            print("[ERROR] El ID debe ser un número entero válido.")
        except Exception as e:
            print(f"[ERROR] {e}")

    def buscar_por_texto(self):
        try:
            texto = input("Ingrese texto a buscar: ").strip()
            if not texto:
                print("[ERROR] El texto de búsqueda no puede estar vacío.")
                return

            success, rows = self.model.search_by_text(texto)
            if not success:
                raise DatabaseOperationError(rows)

            disenadores = [
                Disenador(
                    id_disenador=row[0],
                    nombres=row[1],
                    apellidos=row[2],
                    especialidad=row[3],
                    anos_experiencia=row[4],
                )
                for row in rows
            ]

            print("\n--- RESULTADOS DE BÚSQUEDA ---")
            if not disenadores:
                print("No se encontraron coincidencias.")
                return
            for d in disenadores:
                print(d)
        except Exception as e:
            print(f"[ERROR] {e}")

    def crear(self):
        try:
            datos = self._solicitar_datos_disenador()
            nuevo_disenador = Disenador(
                nombres=datos["nombres"],
                apellidos=datos["apellidos"],
                especialidad=datos["especialidad"],
                anos_experiencia=datos["anos_experiencia"],
            )

            success, err = self.model.insert(
                nuevo_disenador.nombres,
                nuevo_disenador.apellidos,
                nuevo_disenador.especialidad,
                nuevo_disenador.anos_experiencia,
            )
            if not success:
                raise DatabaseOperationError(err)

            print("¡Diseñador registrado exitosamente!")
        except ValidationError as ve:
            print(f"[ERROR] Error de validación: {ve}")
