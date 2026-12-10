"""
controllers/login_controller.py
───────────────────────────────
Controlador de consola para la autenticación de usuarios y registro de accesos.
"""

from models.auth_model import AuthModel


class LoginController:

    def __init__(self, db):
        self.db = db
        self.auth_model = AuthModel(db)

    def solicitar_credenciales(self):
        """Solicita usuario y contraseña por consola."""
        print("\n=== INICIO DE SESIÓN ===")
        username = input("Usuario: ").strip()
        password = input("Contraseña: ").strip()
        return username, password

    def validar_acceso(self, username, password):
        """Valida las credenciales en la base de datos y registra el LOGIN en auditoría si es exitoso."""
        username = (username or "").strip()
        password = (password or "").strip()

        if not username or not password:
            print("[AVISO] Campos Vacíos: por favor ingresa tu usuario y contraseña.")
            return None

        try:
            connection = self.db.get_connection() if hasattr(self.db, "get_connection") else self.db.connection
            with connection.cursor() as cursor:
                # Buscamos el usuario en la base de datos verificando estado activo
                query = "SELECT id_usuario, username, rol, estado FROM usuarios WHERE username = %s AND password = %s"
                cursor.execute(query, (username, password))
                usuario = cursor.fetchone()

                if usuario:
                    id_usuario, db_user, rol, estado = usuario

                    if str(estado).upper() == "INACTIVO":
                        print("[ACCESO DENEGADO] Este usuario ha sido dado de baja del sistema.")
                        return None

                    # 🛡️ REGISTRO AUTOMÁTICO DE LOGIN EN LA AUDITORÍA
                    self.auth_model.registrar_log(
                        usuario=db_user,
                        modulo="AUTENTICACIÓN",
                        accion="LOGIN",
                        detalle=f"Inicio de sesión exitoso para {db_user} (Rol: {rol})."
                    )

                    print(f"[OK] Bienvenido, {db_user} (Rol: {rol}).")
                    return usuario  # Retorna la tupla con los datos del usuario

                print("[ERROR] Credenciales Incorrectas: usuario o contraseña inválidos.")
                return None

        except Exception as e:
            print(f"[ERROR DE CONEXIÓN] No se pudo validar el acceso:\n{e}")
            return None

    def ejecutar_login(self, max_intentos=3):
        """Ejecuta el bucle de inicio de sesión por consola."""
        for intento in range(1, max_intentos + 1):
            username, password = self.solicitar_credenciales()
            usuario = self.validar_acceso(username, password)
            if usuario:
                return usuario
            if intento < max_intentos:
                print(f"Intento {intento} de {max_intentos}. Intenta nuevamente.")
        print("Se alcanzó el número máximo de intentos.")
        return None

