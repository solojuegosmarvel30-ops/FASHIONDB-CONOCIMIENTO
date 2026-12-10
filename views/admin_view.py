"""
views/admin_view.py
───────────────────
Vista de consola para Administración: gestión de empleados y auditoría.
"""


class AdminView:

    def __init__(self, controller=None):
        self.controller = controller

    def mostrar_titulo(self):
        print("\n=== PANEL DE ADMINISTRACIÓN Y CONTROL DE PERSONAL ===")

    def mostrar_usuarios(self, registros):
        print("\n--- EMPLEADOS Y ROLES ---")
        if not registros:
            print("No hay usuarios registrados.")
            return
        for reg in registros:
            print(f"ID: {reg[0]} | Usuario: {reg[1]} | Rol: {reg[2]} | Estado: {reg[3]}")

    def mostrar_auditoria(self, registros):
        print("\n--- BITÁCORA DE AUDITORÍA ---")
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

    def solicitar_datos_usuario(self):
        print("\n--- CREAR NUEVO EMPLEADO / ROL ---")
        roles = ["DISENADOR", "BODEGA", "PRODUCCION", "COMERCIAL", "ADMIN"]
        print("Roles disponibles:", ", ".join(roles))
        return {
            "nombre_completo": input("Nombre completo (opcional): ").strip(),
            "username": input("Usuario para login: ").strip(),
            "password": input("Contraseña: ").strip(),
            "rol": input("Rol / Módulo autorizado [DISENADOR]: ").strip().upper() or "DISENADOR",
        }

    def solicitar_id_usuario(self):
        return input("\nIngrese el ID del empleado a dar de baja: ").strip()

    def confirmar_accion(self, mensaje):
        resp = input(f"{mensaje} (s/n): ").strip().lower()
        return resp in ("s", "si", "sí")

    def mostrar_mensaje(self, mensaje):
        print(f"[INFO] {mensaje}")

    def mostrar_error(self, mensaje):
        print(f"[ERROR] {mensaje}")

    def mostrar_menu(self):
        self.mostrar_titulo()
        print("1. Listar empleados")
        print("2. Crear nuevo empleado")
        print("3. Dar de baja empleado")
        print("4. Ver bitácora de auditoría")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
