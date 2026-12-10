"""
views/bodega_view.py
────────────────────
Vista de consola del módulo de Bodega Central.
"""


class BodegaView:

    def __init__(self, controller=None):
        self.controller = controller

    def mostrar_titulo(self):
        print("\n=== CONTROL DE BODEGA CENTRAL Y LOGÍSTICA ===")

    def mostrar_inventario(self, registros):
        print("\n--- INVENTARIO DE BODEGA ---")
        if not registros:
            print("No hay artículos registrados en bodega.")
            return
        for idx, reg in enumerate(registros):
            id_inv = reg[0]
            tipo = reg[1]
            codigo = reg[4] or "N/A"
            nombre = reg[3] or "Sin Nombre"
            stock = float(reg[5]) if reg[5] is not None else 0.0
            stock_min = float(reg[6]) if reg[6] is not None else 0.0
            ubicacion = reg[7] or "N/A"
            alerta = " [STOCK BAJO]" if stock <= stock_min else ""

            print(
                f"[{idx}] ID: {id_inv} | Tipo: {tipo} | Código: {codigo} | "
                f"Artículo: {nombre} | Stock Actual: {stock:.2f} | "
                f"Stock Mínimo: {stock_min:.2f}{alerta} | Ubicación: {ubicacion}"
            )

    def solicitar_movimiento(self, tipo_movimiento, total_items):
        etiqueta = "Recepción de Taller" if tipo_movimiento == "ENTREGA_TALLER" else "Despacho a Tienda"
        print(f"\n--- {etiqueta.upper()} ---")
        raw_idx = input(f"Seleccione el índice del artículo (0-{total_items - 1}): ").strip()
        raw_cant = input("Cantidad a mover: ").strip()
        observacion = input("Observación / Motivo (opcional): ").strip() or None
        return raw_idx, raw_cant, observacion

    def mostrar_mensaje(self, mensaje):
        print(f"[INFO] {mensaje}")

    def mostrar_error(self, mensaje):
        print(f"[ERROR] {mensaje}")

    def mostrar_menu(self):
        self.mostrar_titulo()
        print("1. Ver inventario de bodega")
        print("2. Registrar recepción de taller")
        print("3. Registrar despacho a tienda")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
