"""
controllers/admin_controller.py
───────────────────────────────
Controlador de consola para la gestión de personal, roles y auditoría de seguridad.
"""

from models.auth_model import AuthModel


class AdminController:

    def __init__(self, db, view=None, usuario_actual="admin"):
        self.db = db
        self.view = view
        self.usuario_actual = usuario_actual
        self.auth_model = AuthModel(db)

    def _get_connection(self):
        return self.db.get_connection() if hasattr(self.db, "get_connection") else self.db.connection

    def actualizar_tabla_usuarios(self):
        """Lista los empleados registrados en el sistema."""
        print("\n--- USUARIOS DEL SISTEMA ---")
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute("SELECT id_usuario, username, rol, estado FROM usuarios")
                registros = cursor.fetchall()
                if not registros:
                    print("No hay usuarios registrados.")
                    return []
                for reg in registros:
                    print(f"ID: {reg[0]} | Usuario: {reg[1]} | Rol: {reg[2]} | Estado: {reg[3]}")
                return registros
        except Exception as e:
            print(f"[ERROR] Error al cargar usuarios: {e}")
            return []

    def actualizar_tabla_auditoria(self):
        """Muestra los registros de auditoría agrupando acciones bajo su sesión LOGIN."""
        print("\n--- AUDITORÍA DEL SISTEMA ---")
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id_log, usuario, modulo, accion, detalle, fecha FROM auditoria ORDER BY fecha ASC"
                )
                registros = cursor.fetchall()
                if not registros:
                    print("No hay registros de auditoría.")
                    return

                sesion_activa = None
                for reg in registros:
                    id_log, usuario, modulo, accion, detalle, fecha = reg
                    if str(accion).upper() == "LOGIN":
                        sesion_activa = usuario
                        print(f"\n[SESIÓN] #{id_log} | Usuario: {usuario} | Módulo: {modulo} | Fecha: {fecha} | {detalle}")
                    elif sesion_activa and usuario == sesion_activa:
                        print(f"   ↳ [ACCIÓN] #{id_log} | Módulo: {modulo} | {accion} | Fecha: {fecha} | {detalle}")
                    else:
                        print(f"[DIRECTO] #{id_log} | Usuario: {usuario} | Módulo: {modulo} | {accion} | Fecha: {fecha} | {detalle}")
        except Exception as e:
            print(f"[ERROR] Error al cargar auditoría: {e}")

    def crear_usuario_consola(self):
        """Solicita datos por consola y registra un nuevo usuario/empleado."""
        print("\n--- REGISTRAR NUEVO EMPLEADO / ROL ---")
        nombre_completo = input("Nombre completo (opcional): ").strip()
        username = input("Usuario para login: ").strip()
        password = input("Contraseña: ").strip()

        roles = ["DISENADOR", "BODEGA", "PRODUCCION", "COMERCIAL", "ADMIN"]
        print("Roles disponibles:", ", ".join(roles))
        rol = input("Rol / Módulo autorizado [DISENADOR]: ").strip().upper() or "DISENADOR"
        if rol not in roles:
            print("[AVISO] Rol no reconocido; se asignará DISENADOR.")
            rol = "DISENADOR"

        if not username or not password:
            print("[AVISO] Campos vacíos: por favor completa el usuario y la contraseña.")
            return

        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                query = "INSERT INTO usuarios (username, password, rol, estado) VALUES (%s, %s, %s, 'ACTIVO')"
                cursor.execute(query, (username, password, rol))
                connection.commit()

            detalle_log = f"Se creó el usuario {username} con rol {rol}."
            if nombre_completo:
                detalle_log = f"Se creó el usuario {username} ({nombre_completo}) con rol {rol}."

            print(f"[ÉXITO] Usuario '{username}' creado con rol {rol}. Ya puede iniciar sesión.")
            self.auth_model.registrar_log(self.usuario_actual, "ADMINISTRACION", "CREAR_USUARIO", detalle_log)
            self.actualizar_tabla_usuarios()
        except Exception as e:
            print(f"[ERROR] No se pudo crear el usuario (es posible que el login ya exista):\n{e}")

    def eliminar_usuario_seleccionado(self):
        """Elimina o da de baja un empleado seleccionado en consola."""
        usuarios = self.actualizar_tabla_usuarios()
        if not usuarios:
            return

        raw_id = input("\nIngrese el ID del empleado a dar de baja: ").strip()
        try:
            id_user = int(raw_id)
        except ValueError:
            print("[AVISO] El ID debe ser un número entero.")
            return

        usuario_obj = next((u for u in usuarios if u[0] == id_user), None)
        if not usuario_obj:
            print(f"[AVISO] No se encontró un usuario con ID {id_user}.")
            return

        nombre_user = str(usuario_obj[1])
        if nombre_user.lower() in ("admin", "master"):
            print("[ERROR] Acción denegada: no se puede eliminar al usuario administrador principal del sistema.")
            return

        confirmar = input(
            f"¿Estás seguro de dar de baja al empleado '{nombre_user}'? Esto revocará su acceso inmediato (s/n): "
        ).strip().lower()
        if confirmar not in ("s", "si", "sí"):
            print("Operación cancelada.")
            return

        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (id_user,))
                connection.commit()

            print(f"[ÉXITO] El empleado {nombre_user} ha sido dado de baja correctamente.")
            self.auth_model.registrar_log(
                self.usuario_actual,
                "ADMINISTRACION",
                "BAJA_EMPLEADO",
                f"Se dio de baja al usuario {nombre_user}.",
            )
            self.actualizar_tabla_usuarios()
        except Exception as e:
            print(f"[ERROR] No se pudo procesar la baja:\n{e}")

    def menu_consola(self):
        while True:
            print("\n=== MÓDULO DE ADMINISTRACIÓN Y AUDITORÍA (CONSOLA) ===")
            print("1. Listar usuarios")
            print("2. Crear nuevo usuario")
            print("3. Dar de baja usuario")
            print("4. Ver auditoría")
            print("0. Volver")
            op = input("Opción: ").strip()

            if op == "1":
                self.actualizar_tabla_usuarios()
            elif op == "2":
                self.crear_usuario_consola()
            elif op == "3":
                self.eliminar_usuario_seleccionado()
            elif op == "4":
                self.actualizar_tabla_auditoria()
            elif op == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
