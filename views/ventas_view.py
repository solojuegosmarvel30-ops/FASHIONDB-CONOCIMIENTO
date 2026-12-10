"""
views/ventas_view.py
────────────────────
Vista de consola para Ventas: registro POS, carrito de compras,
historial de ventas, detalle y generación/consulta de factura.
"""


class VentasView:

    FORMAS_PAGO = [
        "Efectivo",
        "Tarjeta Crédito",
        "Tarjeta Débito",
        "Transferencia",
        "PSE",
    ]

    def __init__(self, controller=None):
        self.controller = controller
        self._tiendas = []
        self._inventario_tienda = []
        self._carrito = []
        self._total_carrito = 0.0
        self._ventas = []
        self._detalles = []
        self._venta_seleccionada_id = None
        self._formulario = {
            "codigo_tienda": "",
            "cliente": "",
            "vendedor": "",
            "forma_pago": "Efectivo",
            "cantidad": "1",
        }

    def mostrar_titulo(self):
        print("\n=== PUNTO DE VENTA (POS) Y GESTIÓN DE VENTAS ===")

    def set_tiendas(self, tiendas):
        self._tiendas = list(tiendas or [])

    def mostrar_tiendas(self):
        print("\n--- TIENDAS DISPONIBLES ---")
        if not self._tiendas:
            print("No hay tiendas disponibles.")
            return
        for idx, t in enumerate(self._tiendas):
            print(f"[{idx}] {t[0]} - {t[1]}")

    def set_inventario_tienda(self, items_inventario):
        self._inventario_tienda = list(items_inventario or [])

    def mostrar_inventario_tienda(self):
        print("\n--- INVENTARIO DE LA TIENDA ---")
        if not self._inventario_tienda:
            print("No hay artículos en inventario para la tienda seleccionada.")
            return
        for idx, row in enumerate(self._inventario_tienda):
            desc = self.formatear_item_inventario(row)
            print(f"[{idx}] {desc}")

    @staticmethod
    def formatear_item_inventario(row):
        return f"{row[2]} ({row[3]}) | Talla: {row[4]} | Color: {row[5]} | Stock: {row[6]} | ${row[8]}"

    def actualizar_carrito_ui(self, carrito, total):
        self._carrito = list(carrito or [])
        try:
            self._total_carrito = float(total or 0.0)
        except (TypeError, ValueError):
            self._total_carrito = 0.0

    def mostrar_carrito(self):
        print("\n--- CARRITO DE COMPRA ACTUAL ---")
        if not self._carrito:
            print("El carrito está vacío.")
            print(f"TOTAL: $ {self._total_carrito:,.2f}")
            return

        for idx, item in enumerate(self._carrito):
            prenda = item.get("nombre_prenda", "")
            talla = item.get("talla", "")
            color = item.get("color", "")
            cant = item.get("cantidad", 0)
            precio = float(item.get("precio_unitario", 0.0) or 0.0)
            subtotal = float(item.get("subtotal", 0.0) or 0.0)
            print(
                f"[{idx}] Prenda: {prenda} | Talla: {talla} | Color: {color} | "
                f"Cant.: {cant} | Precio: ${precio:,.2f} | Subtotal: ${subtotal:,.2f}"
            )
        print(f"TOTAL: $ {self._total_carrito:,.2f}")

    def set_ventas_data(self, rows):
        self._ventas = [tuple(r) if isinstance(r, (list, tuple)) else r for r in (rows or [])]

    def ordenar_filas_ventas(self, col_index, reverse=False, rows=None):
        items = [tuple(r) if isinstance(r, (list, tuple)) else r for r in (rows if rows is not None else self._ventas)]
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

    def mostrar_ventas(self, rows=None):
        items = rows if rows is not None else self._ventas
        print("\n--- HISTORIAL DE VENTAS REGISTRADAS ---")
        if not items:
            print("No hay ventas registradas.")
            return
        for idx, row in enumerate(items):
            print(f"[{idx}] {row}")

    def set_detalle_data(self, rows):
        self._detalles = [tuple(r) if isinstance(r, (list, tuple)) else r for r in (rows or [])]

    def mostrar_detalle_venta(self, rows=None):
        items = rows if rows is not None else self._detalles
        print("\n--- DETALLE DE LA VENTA ---")
        if not items:
            print("No hay ítems de detalle para mostrar.")
            return
        for idx, row in enumerate(items):
            print(f"[{idx}] {row}")

    def solicitar_datos_facturacion(self, datos_actuales=None):
        actual = datos_actuales or self._formulario
        t_def = str(actual.get("codigo_tienda", "") or "").strip()
        cli_def = str(actual.get("cliente", "") or "").strip()
        ven_def = str(actual.get("vendedor", "") or "").strip()
        pag_def = str(actual.get("forma_pago", "Efectivo") or "Efectivo").strip()

        if self._tiendas:
            self.mostrar_tiendas()

        cod_tienda = input(f"Código Tienda [{t_def}]: ").strip() if t_def else input("Código Tienda: ").strip()
        cod_tienda = cod_tienda or t_def

        cliente = input(f"Cliente [{cli_def}]: ").strip() if cli_def else input("Cliente: ").strip()
        cliente = cliente or cli_def

        vendedor = input(f"Vendedor [{ven_def}]: ").strip() if ven_def else input("Vendedor: ").strip()
        vendedor = vendedor or ven_def

        print("Formas de pago:", ", ".join(self.FORMAS_PAGO))
        forma_pago = input(f"Forma de Pago [{pag_def}]: ").strip() or pag_def

        self._formulario.update({
            "codigo_tienda": cod_tienda,
            "cliente": cliente,
            "vendedor": vendedor,
            "forma_pago": forma_pago,
        })
        return self.get_form_data()

    def solicitar_item_carrito(self):
        self.mostrar_inventario_tienda()
        seleccion = ""
        if self._inventario_tienda:
            raw_idx = input(f"Seleccione índice de inventario (0-{len(self._inventario_tienda) - 1}) o texto: ").strip()
            if raw_idx.isdigit():
                idx = int(raw_idx)
                if 0 <= idx < len(self._inventario_tienda):
                    seleccion = self.formatear_item_inventario(self._inventario_tienda[idx])
                else:
                    seleccion = raw_idx
            else:
                seleccion = raw_idx
        else:
            seleccion = input("Ítem de inventario / prenda: ").strip()

        cant_def = str(self._formulario.get("cantidad", "1") or "1").strip()
        cantidad = input(f"Cantidad [{cant_def}]: ").strip() or cant_def
        self._formulario["cantidad"] = cantidad
        return seleccion, cantidad

    def solicitar_indice_carrito(self):
        self.mostrar_carrito()
        if not self._carrito:
            return None
        return input(f"Seleccione el índice del ítem a quitar (0-{len(self._carrito) - 1}): ").strip()

    def seleccionar_venta_historial(self):
        if not self._ventas:
            print("No hay ventas en el historial.")
            return None
        self.mostrar_ventas(self._ventas)
        raw_idx = input(f"Seleccione el índice de venta (0-{len(self._ventas) - 1}): ").strip()
        if raw_idx.isdigit():
            idx = int(raw_idx)
            if 0 <= idx < len(self._ventas):
                fila = self._ventas[idx]
                venta_id = fila[0] if isinstance(fila, (list, tuple)) and len(fila) > 0 else fila
                self._venta_seleccionada_id = venta_id
                return venta_id
        return None

    def get_form_data(self):
        return {
            "codigo_tienda": self._formulario.get("codigo_tienda", ""),
            "cliente": self._formulario.get("cliente", ""),
            "vendedor": self._formulario.get("vendedor", ""),
            "forma_pago": self._formulario.get("forma_pago", "Efectivo"),
        }

    def get_selected_inventario_str(self):
        if not self._inventario_tienda:
            return ""
        return self.formatear_item_inventario(self._inventario_tienda[0])

    def get_cantidad_input(self):
        return str(self._formulario.get("cantidad", "1") or "1").strip()

    def get_selected_venta_id(self):
        return self._venta_seleccionada_id

    def limpiar_formulario_venta(self):
        self._formulario["cliente"] = ""
        self._formulario["vendedor"] = ""
        self._formulario["cantidad"] = "1"
        self._carrito = []
        self._total_carrito = 0.0

    def mostrar_mensaje(self, mensaje):
        print(f"[INFO] {mensaje}")

    def mostrar_error(self, mensaje):
        print(f"[ERROR] {mensaje}")

    def confirmar_accion(self, mensaje):
        resp = input(f"{mensaje} (s/n): ").strip().lower()
        return resp in ("s", "si", "sí")

    def mostrar_menu(self):
        self.mostrar_titulo()
        print("1. Configurar datos de facturación")
        print("2. Agregar producto al carrito")
        print("3. Quitar producto del carrito")
        print("4. Ver carrito y total")
        print("5. Procesar venta")
        print("6. Ver historial de ventas")
        print("7. Ver detalle de una venta")
        print("8. Generar / Ver factura PDF de venta")
        print("9. Limpiar formulario de venta")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
