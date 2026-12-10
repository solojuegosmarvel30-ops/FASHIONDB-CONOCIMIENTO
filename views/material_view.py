"""
views/material_view.py
──────────────────────
Vista de consola para Materiales: captura de datos, listado, ordenamiento
y cálculo dinámico de totales de stock.
"""


class MaterialView:

    def __init__(self, controller=None):
        self.controller = controller
        self._ultimo_formulario = {}
        self._filas = []

    def mostrar_titulo(self):
        print("\n=== GESTIÓN DE MATERIALES ===")

    @staticmethod
    def _normalizar_fila(row):
        if isinstance(row, dict):
            id_mat = row.get("codigo_material", row.get("id", ""))
            nombre = row.get("nombre", "")
            tipo = row.get("tipo", "")
            stock = row.get("stock_minimo", row.get("stock", 0))
            comp = row.get("composicion", "")
            desc = row.get("descripcion", "")
            return (id_mat, nombre, tipo, stock, comp, desc)

        if isinstance(row, (list, tuple)):
            if len(row) > 10:
                return (row[0], row[1], row[2], row[10], row[4], row[3])
            id_mat = row[0] if len(row) > 0 else ""
            nombre = row[1] if len(row) > 1 else ""
            tipo = row[2] if len(row) > 2 else ""
            stock = row[3] if len(row) > 3 else 0
            comp = row[4] if len(row) > 4 else ""
            desc = row[5] if len(row) > 5 else ""
            return (id_mat, nombre, tipo, stock, comp, desc)

        return (row, "", "", 0, "", "")

    def calcular_totales(self, rows=None):
        items = rows if rows is not None else self._filas
        total_items = len(items)
        suma_stock = 0.0

        for raw_row in items:
            fila = self._normalizar_fila(raw_row)
            if len(fila) > 3:
                try:
                    val_str = str(fila[3]).replace(",", "").strip()
                    suma_stock += float(val_str)
                except ValueError:
                    pass

        return total_items, suma_stock

    def mostrar_totales(self, rows=None):
        total_items, suma_stock = self.calcular_totales(rows)
        stock_fmt = f"{int(suma_stock):,}" if suma_stock.is_integer() else f"{suma_stock:,.2f}"
        print("\n--- RESUMEN DE MATERIALES ---")
        print(f"Total Registros: {total_items} | Stock Total Acumulado: {stock_fmt}")

    def mostrar_materiales(self, rows=None):
        items = rows if rows is not None else self._filas
        print("\n--- LISTADO DE MATERIALES ---")
        if not items:
            print("No hay materiales registrados.")
            self.mostrar_totales([])
            return

        for idx, raw_row in enumerate(items):
            id_mat, nombre, tipo, stock, comp, desc = self._normalizar_fila(raw_row)
            print(
                f"[{idx}] ID: {id_mat} | Nombre: {nombre} | Tipo: {tipo} | "
                f"Stock: {stock} | Composición: {comp} | Descripción: {desc}"
            )
        self.mostrar_totales(items)

    def ordenar_filas(self, col_index, reverse=False, rows=None):
        items = [self._normalizar_fila(r) for r in (rows if rows is not None else self._filas)]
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

    def solicitar_datos_formulario(self, datos_actuales=None, incluir_id=False):
        actual = datos_actuales or {}
        datos = {}

        if incluir_id:
            id_def = str(actual.get("codigo_material", actual.get("id", "")) or "").strip()
            prompt_id = f"ID / Código [{id_def}]: " if id_def else "ID / Código: "
            datos["codigo_material"] = input(prompt_id).strip() or id_def
        else:
            datos["codigo_material"] = str(actual.get("codigo_material", actual.get("id", "")) or "").strip()

        nom_def = str(actual.get("nombre", "") or "").strip()
        datos["nombre"] = input(f"Nombre [{nom_def}]: ").strip() if nom_def else input("Nombre: ").strip()

        tip_def = str(actual.get("tipo", "") or "").strip()
        datos["tipo"] = input(f"Tipo [{tip_def}]: ").strip() if tip_def else input("Tipo: ").strip()

        stk_def = str(actual.get("stock_minimo", actual.get("stock", "")) or "").strip()
        datos["stock_minimo"] = input(f"Stock [{stk_def}]: ").strip() if stk_def else input("Stock: ").strip()

        comp_def = str(actual.get("composicion", "") or "").strip()
        datos["composicion"] = (
            input(f"Composición [{comp_def}]: ").strip() if comp_def else input("Composición: ").strip()
        )

        desc_def = str(actual.get("descripcion", "") or "").strip()
        datos["descripcion"] = (
            input(f"Descripción [{desc_def}]: ").strip() if desc_def else input("Descripción: ").strip()
        )

        self._ultimo_formulario = dict(datos)
        return datos

    def get_form_data(self):
        return dict(self._ultimo_formulario)

    def set_form_data(self, data):
        if isinstance(data, dict):
            self._ultimo_formulario = {
                "codigo_material": str(data.get("codigo_material", data.get("id", "")) or ""),
                "nombre": str(data.get("nombre", "") or ""),
                "tipo": str(data.get("tipo", "") or ""),
                "stock_minimo": str(data.get("stock_minimo", data.get("stock", "")) or ""),
                "composicion": str(data.get("composicion", "") or ""),
                "descripcion": str(data.get("descripcion", "") or ""),
            }
        elif isinstance(data, (list, tuple)):
            id_mat, nombre, tipo, stock, comp, desc = self._normalizar_fila(data)
            self._ultimo_formulario = {
                "codigo_material": str(id_mat or ""),
                "nombre": str(nombre or ""),
                "tipo": str(tipo or ""),
                "stock_minimo": str(stock if stock is not None else ""),
                "composicion": str(comp or ""),
                "descripcion": str(desc or ""),
            }

    def clear_form(self):
        self._ultimo_formulario = {}

    def set_tree_data(self, rows):
        self._filas = [self._normalizar_fila(r) for r in (rows or [])]

    def get_selected_tree_values(self):
        if not self._filas:
            return None
        self.mostrar_materiales(self._filas)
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
        print("1. Listar materiales y totales")
        print("2. Guardar material")
        print("3. Actualizar material")
        print("4. Eliminar material")
        print("5. Buscar material")
        print("6. Ordenar listado")
        print("7. Limpiar formulario")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
