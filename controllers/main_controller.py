"""
controllers/main_controller.py
─────────────────────────────────
CONTROLADOR principal de consola: Gestiona autenticación, menú principal y módulos del ERP.
"""

from models.database import DatabaseConnector
from models.auth_model import AuthModel
from controllers.login_controller import LoginController
from controllers.material_controller import MaterialController
from controllers.insumo_controller import InsumoController
from controllers.bodega_controller import BodegaController
from controllers.prenda_controller import PrendaController
from controllers.tiendas_controller import TiendasController
from controllers.inventario_controller import InventarioController
from controllers.talleres_controller import TalleresController
from controllers.ventas_controller import VentasController
from controllers.admin_controller import AdminController

try:
    from controllers.disenador_controller import DisenadorController
except ImportError:
    DisenadorController = None


class MainController:

    def __init__(self, db_config: dict):
        self.db_config = db_config
        self.db = DatabaseConnector(db_config)

        ok, err = self.db.connect()
        if not ok:
            print(f"[ERROR DE CONEXIÓN] No se pudo conectar a la base de datos:\n{err}")
            raise SystemExit(1)

        self.auth_model = AuthModel(self.db)
        self.usuario_valido = None
        self.username_actual = "Sistema"
        self.rol_usuario_actual = "INVITADO"

    def procesar_login(self, usuario_info):
        """Guarda la sesión del usuario autenticado y registra el acceso."""
        if not usuario_info:
            print("[ACCESO DENEGADO] Usuario o contraseña incorrectos, o usuario inactivo.")
            return False

        self.usuario_valido = usuario_info
        self.username_actual = usuario_info[1]

        val_3 = str(usuario_info[3]).upper() if len(usuario_info) > 3 else ""
        if val_3 in ["ACTIVO", "INACTIVO"]:
            self.rol_usuario_actual = str(usuario_info[4]) if len(usuario_info) > 4 else "ADMINISTRADOR"
        else:
            self.rol_usuario_actual = str(usuario_info[3])

        nombre_completo = usuario_info[2] if len(usuario_info) > 2 else self.username_actual

        self.auth_model.registrar_log(
            self.username_actual,
            "AUTENTICACIÓN",
            "LOGIN",
            f"Inicio de sesión exitoso en consola para {nombre_completo} ({self.rol_usuario_actual})."
        )
        return True

    def on_closing(self):
        self.db.disconnect()
        print("Conexión cerrada. ¡Hasta pronto!")

    def _mostrar_menu_principal(self):
        print("\n" + "=" * 48)
        print(f"  ERP MODA (CONSOLA) | Usuario: {self.username_actual} ({self.rol_usuario_actual})")
        print("=" * 48)
        print("1. Materiales")
        print("2. Insumos")
        print("3. Bodega")
        print("4. Prendas")
        print("5. Tiendas")
        print("6. Inventario")
        print("7. Talleres")
        print("8. Ventas")
        print("9. Administración / Auditoría")
        print("10. Diseñadores")
        print("0. Salir")
        return input("Seleccione una opción: ").strip()

    def _ejecutar_submenu_crud(self, nombre_modulo, controlador):
        while True:
            print(f"\n--- MÓDULO: {nombre_modulo.upper()} ---")
            print("1. Listar / Ver todos")
            print("2. Buscar")
            print("3. Guardar / Crear")
            print("4. Actualizar")
            print("5. Eliminar")
            print("0. Volver al menú principal")
            op = input("Opción: ").strip()

            if op == "1" and hasattr(controlador, "cargar_lista"):
                controlador.cargar_lista()
            elif op == "2" and hasattr(controlador, "buscar"):
                controlador.buscar()
            elif op == "3" and hasattr(controlador, "guardar"):
                controlador.guardar()
            elif op == "4" and hasattr(controlador, "actualizar"):
                controlador.actualizar()
            elif op == "5" and hasattr(controlador, "eliminar"):
                controlador.eliminar()
            elif op == "0":
                break
            else:
                print("[AVISO] Opción no válida o no disponible en este módulo.")

    def _abrir_modulo_flexible(self, nombre_modulo, controlador):
        """Ejecuta menu_consola() si existe; si no, usa el submenú CRUD genérico."""
        if controlador is None:
            print(f"[INFO] El controlador de {nombre_modulo} aún no está disponible.")
            return

        if hasattr(controlador, "menu_consola") and callable(controlador.menu_consola):
            controlador.menu_consola()
        elif any(hasattr(controlador, m) for m in ("cargar_lista", "buscar", "guardar", "actualizar", "eliminar")):
            self._ejecutar_submenu_crud(nombre_modulo, controlador)
        else:
            print(f"[INFO] {controlador.__class__.__name__} aún no tiene menú de consola disponible.")

    def run(self):
        """Inicia el flujo de la aplicación en consola."""
        login_ctrl = LoginController(self.db)
        usuario = login_ctrl.ejecutar_login()

        if not self.procesar_login(usuario):
            self.on_closing()
            return

        material_ctrl = MaterialController(self.db)
        insumo_ctrl = InsumoController(self.db)
        prenda_ctrl = PrendaController(self.db)
        tiendas_ctrl = TiendasController(self.db)
        inventario_ctrl = InventarioController(self.db)
        talleres_ctrl = TalleresController(self.db)
        bodega_ctrl = BodegaController(self.db)
        ventas_ctrl = VentasController(self.db)
        admin_ctrl = AdminController(self.db)
        disenador_ctrl = DisenadorController(self.db) if DisenadorController else None

        try:
            while True:
                opcion = self._mostrar_menu_principal()
                if opcion == "1":
                    self._ejecutar_submenu_crud("Materiales", material_ctrl)
                elif opcion == "2":
                    self._abrir_modulo_flexible("Insumos", insumo_ctrl)
                elif opcion == "3":
                    self._abrir_modulo_flexible("Bodega", bodega_ctrl)
                elif opcion == "4":
                    self._ejecutar_submenu_crud("Prendas", prenda_ctrl)
                elif opcion == "5":
                    self._ejecutar_submenu_crud("Tiendas", tiendas_ctrl)
                elif opcion == "6":
                    self._abrir_modulo_flexible("Inventario", inventario_ctrl)
                elif opcion == "7":
                    self._ejecutar_submenu_crud("Talleres", talleres_ctrl)
                elif opcion == "8":
                    self._abrir_modulo_flexible("Ventas", ventas_ctrl)
                elif opcion == "9":
                    self._abrir_modulo_flexible("Administración / Auditoría", admin_ctrl)
                elif opcion == "10":
                    self._abrir_modulo_flexible("Diseñadores", disenador_ctrl)
                elif opcion == "0":
                    break
                else:
                    print("[AVISO] Opción inválida.")
        finally:
            self.on_closing()
