"""
views/disenador_view.py
───────────────────────
Vista de consola para Diseñadores: captura de datos por entrada estándar,
resolución de rutas de fotografía y listado de registros.
"""

import os


class DisenadorView:

    def __init__(self, controller=None):
        self.controller = controller
        self._ultimo_formulario = {}

    def mostrar_titulo(self):
        print("\n=== GESTIÓN DE DISEÑADORES ===")

    def mostrar_lista(self, rows):
        print("\n--- LISTADO DE DISEÑADORES ---")
        if not rows:
            print("No hay diseñadores registrados.")
            return
        for row in rows:
            print(row)

    def resolver_ruta_foto(self, ruta: str) -> str:
        if not ruta:
            return ""
        ruta_limpia = ruta.strip()
        if not ruta_limpia or ruta_limpia.lower() in ("none", "nan"):
            return ""
        if os.path.exists(ruta_limpia):
            return ruta_limpia
        for candidata in (
            os.path.join("assets", "photos", ruta_limpia),
            os.path.join("assets", ruta_limpia),
            os.path.join("photos", ruta_limpia),
        ):
            if os.path.exists(candidata):
                return candidata
        return ruta_limpia

    def solicitar_datos_formulario(self, datos_actuales=None, incluir_id=False):
        actual = datos_actuales or {}
        datos = {}

        if incluir_id:
            id_def = actual.get("id_disenador", actual.get("id", ""))
            prompt_id = f"ID [{id_def}]: " if id_def != "" else "ID: "
            datos["id_disenador"] = input(prompt_id).strip() or str(id_def)

        nom_def = actual.get("nombres", "")
        datos["nombres"] = input(f"Nombres [{nom_def}]: ").strip() if nom_def else input("Nombres: ").strip()

        ape_def = actual.get("apellidos", "")
        datos["apellidos"] = input(f"Apellidos [{ape_def}]: ").strip() if ape_def else input("Apellidos: ").strip()

        esp_def = actual.get("especialidad", "")
        datos["especialidad"] = (
            input(f"Especialidad [{esp_def}]: ").strip() if esp_def else input("Especialidad: ").strip()
        )

        exp_def = actual.get("anos_experiencia", actual.get("experiencia", "0"))
        datos["anos_experiencia"] = input(f"Años de experiencia [{exp_def}]: ").strip() or str(exp_def)

        img_def = actual.get("fotografia", actual.get("imagen", actual.get("foto", "")))
        prompt_img = f"Ruta de fotografía [{img_def}]: " if img_def else "Ruta de fotografía (opcional): "
        raw_img = input(prompt_img).strip()
        foto_val = raw_img if raw_img else str(img_def or "").strip()
        if foto_val.lower() in ("none", "nan"):
            foto_val = ""
        foto_resuelta = self.resolver_ruta_foto(foto_val)

        datos.update({
            "fotografia": foto_resuelta,
            "imagen": foto_resuelta,
            "foto": foto_resuelta,
        })
        self._ultimo_formulario = dict(datos)
        return datos

    def get_form_data(self):
        return dict(self._ultimo_formulario)

    def set_form_data(self, data):
        if isinstance(data, (list, tuple)):
            foto_val = str(data[5]).strip() if len(data) > 5 and data[5] else ""
            if foto_val.lower() in ("none", "nan"):
                foto_val = ""
            foto_resuelta = self.resolver_ruta_foto(foto_val)
            self._ultimo_formulario = {
                "id_disenador": data[0] if len(data) > 0 else "",
                "nombres": data[1] if len(data) > 1 else "",
                "apellidos": data[2] if len(data) > 2 else "",
                "especialidad": data[3] if len(data) > 3 else "",
                "anos_experiencia": data[4] if len(data) > 4 else "",
                "fotografia": foto_resuelta,
                "imagen": foto_resuelta,
                "foto": foto_resuelta,
            }
        elif isinstance(data, dict):
            foto_val = str(data.get("fotografia", data.get("imagen", data.get("foto", ""))) or "").strip()
            if foto_val.lower() in ("none", "nan"):
                foto_val = ""
            foto_resuelta = self.resolver_ruta_foto(foto_val)
            self._ultimo_formulario = {
                "id_disenador": data.get("id_disenador", data.get("id", "")),
                "nombres": data.get("nombres", ""),
                "apellidos": data.get("apellidos", ""),
                "especialidad": data.get("especialidad", ""),
                "anos_experiencia": data.get("anos_experiencia", data.get("experiencia", "")),
                "fotografia": foto_resuelta,
                "imagen": foto_resuelta,
                "foto": foto_resuelta,
            }

    def clear_form(self):
        self._ultimo_formulario = {}

    def mostrar_mensaje(self, mensaje):
        print(f"[INFO] {mensaje}")

    def mostrar_error(self, mensaje):
        print(f"[ERROR] {mensaje}")

    def confirmar_accion(self, mensaje):
        resp = input(f"{mensaje} (s/n): ").strip().lower()
        return resp in ("s", "si", "sí")

    def mostrar_menu(self):
        self.mostrar_titulo()
        print("1. Listar diseñadores")
        print("2. Guardar diseñador")
        print("3. Actualizar diseñador")
        print("4. Eliminar diseñador")
        print("5. Buscar diseñador")
        print("6. Quitar fotografía")
        print("7. Limpiar formulario")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
