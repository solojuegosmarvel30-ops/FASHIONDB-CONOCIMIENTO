"""
views/prenda_view.py
────────────────────
Vista de consola para Prendas: captura de datos, resolución de rutas de fotografía,
listado, ordenamiento y cálculo dinámico de totales.
"""

import os


class PrendaView:

    def __init__(self, controller=None):
        self.controller = controller
        self._ultimo_formulario = {}
        self._filas = []

    def mostrar_titulo(self):
        print("\n=== CATÁLOGO Y GESTIÓN DE PRENDAS ===")

    def mostrar_prendas(self, rows=None):
        items = rows if rows is not None else self._filas
        print("\n--- LISTADO DE PRENDAS ---")
        if not items:
            print("No hay prendas registradas.")
            self.mostrar_totales([])
            return

        for idx, row in enumerate(items):
            print(f"[{idx}] {row}")
        self.mostrar_totales(items)

    def calcular_totales(self, rows=None):
        items = rows if rows is not None else self._filas
        total_items = len(items)
        suma_precio = 0.0

        for valores in items:
            if isinstance(valores, (list, tuple)) and len(valores) > 6:
                try:
                    val_str = str(valores[6]).replace("$", "").replace(",", "").strip()
                    suma_precio += float(val_str)
                except ValueError:
                    pass

        return total_items, suma_precio

    def mostrar_totales(self, rows=None):
        total_items, suma_precio = self.calcular_totales(rows)
        print("\n--- RESUMEN DE INVENTARIO ---")
        print(f"Total Registros: {total_items} | Precio Total Acumulado: $ {suma_precio:,.2f}")

    def ordenar_filas(self, col_index, reverse=False, rows=None):
        items = [tuple(r) if isinstance(r, (list, tuple)) else r for r in (rows if rows is not None else self._filas)]
        if not items or col_index < 0:
            return items

        def clave(fila):
            val = fila[col_index] if isinstance(fila, (list, tuple)) and len(fila) > col_index else ""
            texto = str(val).strip()
            try:
                return (0, float(texto.replace("$", "").replace(",", "")))
            except ValueError:
                return (1, texto.lower())

        items.sort(key=clave, reverse=reverse)
        return items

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

    def solicitar_datos_formulario(self, datos_actuales=None, incluir_codigo=True):
        actual = datos_actuales or {}
        datos = {}

        if incluir_codigo:
            cod_def = str(actual.get("codigo_prenda", actual.get("codigo", "")) or "").strip()
            prompt_cod = f"Código Prenda [{cod_def}]: " if cod_def else "Código Prenda: "
            datos["codigo_prenda"] = input(prompt_cod).strip() or cod_def
        else:
            datos["codigo_prenda"] = str(actual.get("codigo_prenda", actual.get("codigo", "")) or "").strip()

        nom_def = str(actual.get("nombre", "") or "").strip()
        datos["nombre"] = input(f"Nombre [{nom_def}]: ").strip() if nom_def else input("Nombre: ").strip()

        cat_def = str(actual.get("categoria", "") or "").strip()
        datos["categoria"] = input(f"Categoría [{cat_def}]: ").strip() if cat_def else input("Categoría: ").strip()

        lin_def = str(actual.get("linea", "") or "").strip()
        datos["linea"] = input(f"Línea [{lin_def}]: ").strip() if lin_def else input("Línea: ").strip()

        tem_def = str(actual.get("temporada", "") or "").strip()
        datos["temporada"] = input(f"Temporada [{tem_def}]: ").strip() if tem_def else input("Temporada: ").strip()

        des_def = str(actual.get("descripcion", "") or "").strip()
        datos["descripcion"] = (
            input(f"Descripción [{des_def}]: ").strip() if des_def else input("Descripción: ").strip()
        )

        pre_def = str(actual.get("precio_venta_sugerido", actual.get("precio", "")) or "").strip()
        datos["precio_venta_sugerido"] = (
            input(f"Precio Sugerido [{pre_def}]: ").strip() if pre_def else input("Precio Sugerido: ").strip()
        )

        dis_def = str(actual.get("id_disenador", actual.get("disenador", "")) or "").strip()
        datos["id_disenador"] = (
            input(f"ID Diseñador [{dis_def}]: ").strip() if dis_def else input("ID Diseñador: ").strip()
        )

        img_def = str(actual.get("imagen", actual.get("fotografia", "")) or "").strip()
        prompt_img = f"Ruta de fotografía [{img_def}]: " if img_def else "Ruta de fotografía (opcional): "
        raw_img = input(prompt_img).strip()
        foto_val = raw_img if raw_img else img_def
        if foto_val.lower() in ("none", "nan"):
            foto_val = ""
        datos["imagen"] = self.resolver_ruta_foto(foto_val)

        self._ultimo_formulario = dict(datos)
        return datos

    def get_form_data(self):
        return dict(self._ultimo_formulario)

    def set_form_data(self, data):
        if isinstance(data, dict):
            foto_val = str(data.get("imagen", data.get("fotografia", "")) or "").strip()
            if foto_val.lower() in ("none", "nan"):
                foto_val = ""
            self._ultimo_formulario = {
                "codigo_prenda": str(data.get("codigo_prenda", data.get("codigo", "")) or ""),
                "nombre": str(data.get("nombre", "") or ""),
                "categoria": str(data.get("categoria", "") or ""),
                "linea": str(data.get("linea", "") or ""),
                "temporada": str(data.get("temporada", "") or ""),
                "descripcion": str(data.get("descripcion", "") or ""),
                "precio_venta_sugerido": str(data.get("precio_venta_sugerido", data.get("precio", "")) or ""),
                "id_disenador": str(data.get("id_disenador", data.get("disenador", "")) or ""),
                "imagen": self.resolver_ruta_foto(foto_val),
            }
        elif isinstance(data, (list, tuple)):
            foto_val = str(data[8]).strip() if len(data) > 8 and data[8] is not None else ""
            if foto_val.lower() in ("none", "nan"):
                foto_val = ""
            self._ultimo_formulario = {
                "codigo_prenda": str(data[0]) if len(data) > 0 and data[0] is not None else "",
                "nombre": str(data[1]) if len(data) > 1 and data[1] is not None else "",
                "categoria": str(data[2]) if len(data) > 2 and data[2] is not None else "",
                "linea": str(data[3]) if len(data) > 3 and data[3] is not None else "",
                "temporada": str(data[4]) if len(data) > 4 and data[4] is not None else "",
                "descripcion": str(data[5]) if len(data) > 5 and data[5] is not None else "",
                "precio_venta_sugerido": str(data[6]) if len(data) > 6 and data[6] is not None else "",
                "id_disenador": str(data[7]) if len(data) > 7 and data[7] is not None else "",
                "imagen": self.resolver_ruta_foto(foto_val),
            }

    def clear_form(self):
        self._ultimo_formulario = {}

    def set_tree_data(self, rows):
        self._filas = [tuple(r) if isinstance(r, (list, tuple)) else r for r in (rows or [])]

    def get_selected_tree_values(self):
        if not self._filas:
            return None
        self.mostrar_prendas(self._filas)
        raw_idx = input(f"Seleccione el índice de fila (0-{len(self._filas) - 1}): ").strip()
        if not raw_idx.isdigit():
            return None
        idx = int(raw_idx)
        if 0 <= idx < len(self._filas):
            return self._filas[idx]
        return None

    def mostrar_mensaje(self, mensaje):
        print(f"[INFO] {mensaje}")

    def mostrar_error(self, mensaje):
        print(f"[ERROR] {mensaje}")

    def confirmar_accion(self, mensaje):
        resp = input(f"{mensaje} (s/n): ").strip().lower()
        return resp in ("s", "si", "sí")

    def mostrar_menu(self):
        self.mostrar_titulo()
        print("1. Listar prendas y totales")
        print("2. Guardar prenda")
        print("3. Actualizar prenda")
        print("4. Eliminar prenda")
        print("5. Buscar prenda")
        print("6. Ordenar listado")
        print("7. Quitar fotografía")
        print("8. Limpiar formulario")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
