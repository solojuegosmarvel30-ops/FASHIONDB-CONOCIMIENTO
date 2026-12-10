"""
views/inventario_view.py
────────────────────────
Vista de consola para Inventario: gestión de stock por tienda y prenda,
ordenamiento de registros y cálculo dinámico de totales.
"""


class InventarioView:

    def __init__(self, controller=None):
        self.controller = controller
        self._ultimo_formulario = {}
        self._tiendas = []
        self._prendas = []
        self._filas = []

    def mostrar_titulo(self):
        print("\n=== GESTIÓN DE STOCK / INVENTARIO ===")

    def set_combobox_values(self, tiendas, prendas):
        self._tiendas = list(tiendas or [])
        self._prendas = list(prendas or [])

    def mostrar_catalogos(self):
        if self._tiendas:
            print("\n--- TIENDAS DISPONIBLES ---")
            for t in self._tiendas:
                print(f"Código: {t[0]} | Nombre: {t[1]}")
        if self._prendas:
            print("\n--- PRENDAS DISPONIBLES ---")
            for p in self._prendas:
                print(f"Código: {p[0]} | Nombre: {p[1]}")

    def calcular_totales(self, rows=None):
        items = rows if rows is not None else self._filas
        total_items = len(items)
        suma_stock = 0

        for valores in items:
            if isinstance(valores, (list, tuple)) and len(valores) > 6:
                try:
                    suma_stock += int(float(str(valores[6]).replace(",", "").strip()))
                except ValueError:
                    pass

        return total_items, suma_stock

    def mostrar_totales(self, rows=None):
        total_items, suma_stock = self.calcular_totales(rows)
        print(f"\n--- RESUMEN DE INVENTARIO ---")
        print(f"Total Registros: {total_items} | Unidades Totales en Stock: {suma_stock:,} uds")

    def mostrar_inventario(self, rows=None):
        items = rows if rows is not None else self._filas
        print("\n--- LISTADO DE INVENTARIO ---")
        if not items:
            print("No hay registros de inventario.")
            self.mostrar_totales([])
            return

        for idx, row in enumerate(items):
            print(f"[{idx}] {row}")
        self.mostrar_totales(items)

    def ordenar_filas(self, col_index, reverse=False, rows=None):
        items = list(rows if rows is not None else self._filas)
        if not items or col_index < 0:
            return items

        def clave(fila):
            val = fila[col_index] if len(fila) > col_index else ""
            texto = str(val).strip()
            try:
                return (0, float(texto.replace("$", "").replace(",", "")))
            except ValueError:
                return (1, texto.lower())

        items.sort(key=clave, reverse=reverse)
        return items

    def solicitar_datos_formulario(self, datos_actuales=None, mostrar_catalogos=True):
        actual = datos_actuales or {}
        if mostrar_catalogos:
            self.mostrar_catalogos()

        t_def = str(actual.get("codigo_tienda", "") or "").strip()
        p_def = str(actual.get("codigo_prenda", "") or "").strip()
        tal_def = str(actual.get("talla", "") or "").strip()
        col_def = str(actual.get("color", "") or "").strip()
        can_def = str(actual.get("cantidad_disponible", actual.get("cantidad", "")) or "").strip()
        ubi_def = str(actual.get("ubicacion_tienda", actual.get("ubicacion", "")) or "").strip()
        pre_def = str(actual.get("precio_actual", actual.get("precio", "")) or "").strip()
        rep_def = str(actual.get("fecha_ultima_reposicion", actual.get("reposicion", "")) or "").strip()

        cod_tienda = input(f"Código Tienda [{t_def}]: ").strip() if t_def else input("Código Tienda: ").strip()
        cod_tienda = cod_tienda or t_def

        cod_prenda = input(f"Código Prenda [{p_def}]: ").strip() if p_def else input("Código Prenda: ").strip()
        cod_prenda = cod_prenda or p_def

        talla = input(f"Talla [{tal_def}]: ").strip() if tal_def else input("Talla: ").strip()
        talla = talla or tal_def

        color = input(f"Color [{col_def}]: ").strip() if col_def else input("Color: ").strip()
        color = color or col_def

        cantidad = (
            input(f"Cantidad Disponible [{can_def}]: ").strip()
            if can_def
            else input("Cantidad Disponible: ").strip()
        )
        cantidad = cantidad or can_def

        ubicacion = (
            input(f"Ubicación Física [{ubi_def}]: ").strip()
            if ubi_def
            else input("Ubicación Física: ").strip()
        )
        ubicacion = ubicacion or ubi_def

        precio = (
            input(f"Precio Actual ($) [{pre_def}]: ").strip()
            if pre_def
            else input("Precio Actual ($): ").strip()
        )
        precio = precio or pre_def

        reposicion = (
            input(f"Última Reposición [{rep_def}]: ").strip()
            if rep_def
            else input("Última Reposición (opcional): ").strip()
        )
        reposicion = reposicion or rep_def

        datos = {
            "codigo_tienda": cod_tienda,
            "codigo_prenda": cod_prenda,
            "talla": talla,
            "color": color,
            "cantidad_disponible": cantidad,
            "ubicacion_tienda": ubicacion,
            "precio_actual": precio,
            "fecha_ultima_reposicion": reposicion,
        }
        self._ultimo_formulario = dict(datos)
        return datos

    def get_form_data(self):
        return dict(self._ultimo_formulario)

    def set_form_data(self, data):
        if isinstance(data, dict):
            self._ultimo_formulario = {
                "codigo_tienda": str(data.get("codigo_tienda", "") or ""),
                "codigo_prenda": str(data.get("codigo_prenda", "") or ""),
                "talla": str(data.get("talla", "") or ""),
                "color": str(data.get("color", "") or ""),
                "cantidad_disponible": str(data.get("cantidad_disponible", data.get("cantidad", "")) or ""),
                "ubicacion_tienda": str(data.get("ubicacion_tienda", data.get("ubicacion", "")) or ""),
                "precio_actual": str(data.get("precio_actual", data.get("precio", "")) or ""),
                "fecha_ultima_reposicion": str(data.get("fecha_ultima_reposicion", data.get("reposicion", "")) or ""),
            }
        elif isinstance(data, (list, tuple)):
            self._ultimo_formulario = {
                "codigo_tienda": str(data[0]) if len(data) > 0 and data[0] is not None else "",
                "codigo_prenda": str(data[2]) if len(data) > 2 and data[2] is not None else "",
                "talla": str(data[4]) if len(data) > 4 and data[4] is not None else "",
                "color": str(data[5]) if len(data) > 5 and data[5] is not None else "",
                "cantidad_disponible": str(data[6]) if len(data) > 6 and data[6] is not None else "",
                "ubicacion_tienda": str(data[7]) if len(data) > 7 and data[7] is not None else "",
                "precio_actual": str(data[8]) if len(data) > 8 and data[8] is not None else "",
                "fecha_ultima_reposicion": str(data[9]) if len(data) > 9 and data[9] is not None else "",
            }

    def clear_form(self):
        self._ultimo_formulario = {}

    def set_tree_data(self, rows):
        self._filas = [tuple(r) if isinstance(r, (list, tuple)) else r for r in (rows or [])]

    def get_selected_tree_values(self):
        if not self._filas:
            return None
        self.mostrar_inventario(self._filas)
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
        print("1. Listar inventario y totales")
        print("2. Guardar registro de stock")
        print("3. Actualizar registro de stock")
        print("4. Eliminar registro de stock")
        print("5. Buscar en inventario")
        print("6. Ordenar listado")
        print("7. Limpiar formulario")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
