"""
views/login_view.py
───────────────────
Vista de consola para Bienvenida y Autenticación integrada con LoginController y Auditoría.
"""

import getpass
from controllers.login_controller import LoginController


class LoginView:

    def __init__(self, db, on_login_success=None, controller=None):
        self.db = db
        self.on_login_success = on_login_success
        self.login_controller = controller or LoginController(db)

    def mostrar_bienvenida(self):
        print("\n==========================================")
        print("           FASHIONDB ENTERPRISE           ")
        print("  Sistema de Gestión y Cadena de Suministro")
        print("==========================================")

    def solicitar_credenciales(self, usuario_defecto="admin"):
        self.mostrar_bienvenida()
        prompt_user = f"Usuario [{usuario_defecto}]: " if usuario_defecto else "Usuario: "
        raw_user = input(prompt_user).strip()
        usuario = raw_user or (usuario_defecto or "")

        try:
            password = getpass.getpass("Contraseña: ").strip()
        except Exception:
            password = input("Contraseña: ").strip()

        return usuario, password

    def mostrar_mensaje(self, mensaje):
        print(f"[INFO] {mensaje}")

    def mostrar_error(self, mensaje):
        print(f"[ERROR] {mensaje}")

    def intentar_login(self, usuario=None, password=None):
        if usuario is None or password is None:
            usuario, password = self.solicitar_credenciales()

        if not usuario or not password:
            self.mostrar_error("Por favor ingrese su usuario y contraseña.")
            return None

        usuario_valido = self.login_controller.validar_acceso(usuario, password)

        if usuario_valido:
            self.mostrar_mensaje(f"Acceso concedido para '{usuario_valido[1]}'.")
            if callable(self.on_login_success):
                self.on_login_success(usuario_valido, self)
            return usuario_valido

        self.mostrar_error("Credenciales inválidas o usuario inactivo.")
        return None

    def ejecutar(self, max_intentos=3):
        intentos = 0
        while max_intentos <= 0 or intentos < max_intentos:
            intentos += 1
            usuario_valido = self.intentar_login()
            if usuario_valido:
                return usuario_valido
            if max_intentos > 0 and intentos < max_intentos:
                print(f"Intento {intentos} de {max_intentos}. Intente nuevamente.")

        self.mostrar_error("Se agotaron los intentos de inicio de sesión.")
        return None
