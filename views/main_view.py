"""
views/main_view.py
──────────────────
Vista principal tipo Launchpad en consola con extracción de datos de usuario
y filtrado estricto por rol.
"""


class MainView:

    AREAS = [
        {
            "clave": "LOGISTICA",
            "titulo": "Bodega y Logística",
            "descripcion": "Bodega Central, Insumos y Stock",
            "roles": ["MASTER", "ADMIN", "ADMINISTRADOR", "BODEGA"],
            "modulos": ["Bodega Central", "Insumos y Proveedores", "Inventario General"],
        },
        {
            "clave": "DISENO",
            "titulo": "Diseño y Producto",
            "descripcion": "Diseñadores, Telas y Prendas",
            "roles": ["MASTER", "ADMIN", "ADMINISTRADOR", "DISENADOR"],
            "modulos": ["Diseñadores", "Telas y Materiales", "Catálogo de Prendas"],
        },
        {
            "clave": "PRODUCCION",
            "titulo": "Producción y Talleres",
            "descripcion": "Talleres Satélite y Confección",
            "roles": ["MASTER", "ADMIN", "ADMINISTRADOR", "PRODUCCION"],
            "modulos": ["Gestión de Talleres"],
        },
        {
            "clave": "COMERCIAL",
            "titulo": "Comercial y Tiendas",
            "descripcion": "Ventas POS y Puntos de Venta",
            "roles": ["MASTER", "ADMIN", "ADMINISTRADOR", "COMERCIAL"],
            "modulos": ["Ventas / POS", "Tiendas y Sucursales"],
        },
        {
            "clave": "ADMIN",
            "titulo": "Administración",
            "descripcion": "Auditoría y Seguridad del Sistema",
            "roles": ["MASTER", "ADMIN", "ADMINISTRADOR"],
            "modulos": ["Auditoría del Sistema"],
        },
    ]

    def __init__(self, usuario_info=None, on_select_workspace=None):
        self.usuario_info = usuario_info
        self.on_select_workspace = on_select_workspace
        self.area_actual = None

        if usuario_info:
            self.username = usuario_info[1] if len(usuario_info) > 1 else "Invitado"
            self.nombre_usuario = usuario_info[2] if len(usuario_info) > 2 else self.username

            roles_conocidos = [
                "MASTER", "ADMIN", "ADMINISTRADOR",
                "DISENADOR", "BODEGA", "PRODUCCION", "COMERCIAL"
            ]
            rol_encontrado = "INVITADO"
            for item in usuario_info:
                if str(item).upper() in roles_conocidos:
                    rol_encontrado = str(item).upper()
                    break

            self.rol_usuario = rol_encontrado
        else:
            self.username = "Invitado"
            self.nombre_usuario = "Invitado"
            self.rol_usuario = "N/A"

        self.areas_permitidas = self._obtener_areas_permitidas()

    def _obtener_areas_permitidas(self):
        rol_actual = self.rol_usuario.upper() if self.rol_usuario else ""
        es_admin_global = any(r in rol_actual for r in ["MASTER", "ADMIN", "ADMINISTRADOR"])
        return [
            area for area in self.AREAS
            if es_admin_global or any(r in rol_actual for r in area["roles"])
        ]

    def mostrar_encabezado(self):
        print("\n========================================================")
        print("                  FASHIONDB ENTERPRISE                  ")
        print(f"Usuario: {self.nombre_usuario} ({self.username}) | Rol: {self.rol_usuario}")
        if self.area_actual:
            print(f"Área activa: {self.area_actual['titulo']}")
        print("========================================================")

    def mostrar_launchpad(self):
        self.area_actual = None
        self.mostrar_encabezado()
        print(f"Bienvenido, {self.nombre_usuario}")
        print(f"Panel de Control Autorizado — Rol: {self.rol_usuario}\n")

        if not self.areas_permitidas:
            print("No tiene áreas o módulos asignados para su rol actual.")
            return []

        print("Módulos disponibles:")
        for idx, area in enumerate(self.areas_permitidas, start=1):
            print(f"{idx}. {area['titulo']} — {area['descripcion']}")
        print("0. Cerrar sesión / Salir")
        return self.areas_permitidas

    def mostrar_workspace(self, area):
        self.area_actual = area
        self.mostrar_encabezado()
        print(f"--- {area['titulo'].upper()} ---")
        print(area["descripcion"])
        print("Submódulos del área:")
        for idx, mod in enumerate(area["modulos"], start=1):
            print(f"  {idx}. {mod}")
        print("  0. Volver al Menú Principal")

    def abrir_workspace(self, clave, titulo_area=None):
        for area in self.areas_permitidas:
            if area["clave"] == clave:
                if titulo_area:
                    area = dict(area, titulo=titulo_area)
                self.mostrar_workspace(area)
                if callable(self.on_select_workspace):
                    self.on_select_workspace(area["clave"], area)
                return area
        self.mostrar_error("No tiene permisos para acceder al área solicitada.")
        return None

    def mostrar_mensaje(self, mensaje):
        print(f"[INFO] {mensaje}")

    def mostrar_error(self, mensaje):
        print(f"[ERROR] {mensaje}")

    def ejecutar(self):
        while True:
            areas = self.mostrar_launchpad()
            if not areas:
                break

            opcion = input("\nSeleccione un área: ").strip()
            if opcion == "0":
                self.mostrar_mensaje("Sesión finalizada.")
                break

            if opcion.isdigit():
                idx = int(opcion) - 1
                if 0 <= idx < len(areas):
                    self.abrir_workspace(areas[idx]["clave"], areas[idx]["titulo"])
                    input("\nPresione Enter para volver al menú principal...")
                    continue

            self.mostrar_error("Opción no válida. Intente nuevamente.")
