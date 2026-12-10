"""
controllers/bodega_controller.py
──────────────────────────────────
Controlador de consola para la gestión de Bodega Central y movimientos de stock.
"""

from models.bodega_model import BodegaModel
from models.auth_model import AuthModel


class BodegaController:

    def __init__(self, db, view=None, usuario_actual="admin"):
        self.db = db
        self.view = view
        self.usuario_actual = usuario_actual
        self.model = BodegaModel(db)
        self.auth_model = AuthModel(db)

    def actualizar_tabla_stock(self):
        """Lista los artículos y existencias de la bodega en consola."""
        registros = self.model.listar_inventario_bodega()
        print("\n--- INVENTARIO DE BODEGA CENTRAL ---")
        if not registros:
            print("No hay artículos registrados en bodega.")
            return []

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
                f"Nombre: {nombre} | Stock: {stock:.2f} (Mín: {stock_min:.2f}){alerta} | "
                f"Estante: {ubicacion}"
            )
        return registros

    def registrar_movimiento_consola(self, tipo_movimiento):
        """Solicita los datos por consola y registra recepciones o despachos."""
        registros = self.actualizar_tabla_stock()
        if not registros:
            print("[AVISO] No hay artículos en el inventario de bodega para realizar movimientos.")
            return

        etiqueta = "Recepción de Taller" if tipo_movimiento == "ENTREGA_TALLER" else "Despacho a Tienda"
        print(f"\n--- {etiqueta.upper()} ---")

        try:
            idx = int(input("Seleccione el índice del artículo: ").strip())
            if idx < 0 or idx >= len(registros):
                print("[AVISO] Selección fuera de rango.")
                return

            id_inventario = registros[idx][0]
            cantidad = float(input("Cantidad a mover: ").strip())
            if cantidad <= 0:
                print("[ERROR] La cantidad debe ser un número válido mayor a 0.")
                return
        except ValueError:
            print("[ERROR] Ingrese valores numéricos válidos para índice y cantidad.")
            return

        observacion = input("Observación / Motivo (opcional): ").strip() or None

        exito, mensaje = self.model.registrar_movimiento(
            tipo_movimiento, id_inventario, cantidad, self.usuario_actual, observacion
        )

        if exito:
            print(f"[ÉXITO] {mensaje}")
            self.auth_model.registrar_log(
                self.usuario_actual,
                "BODEGA",
                tipo_movimiento,
                f"Movimiento de {cantidad} unidades en inventario ID {id_inventario}.",
            )
            self.actualizar_tabla_stock()
        else:
            print(f"[ERROR] No se pudo registrar el movimiento:\n{mensaje}")

    def menu_consola(self):
        while True:
            print("\n=== MÓDULO DE BODEGA CENTRAL (CONSOLA) ===")
            print("1. Ver inventario de bodega")
            print("2. Registrar recepción de taller")
            print("3. Registrar despacho a tienda")
            print("0. Volver")
            op = input("Opción: ").strip()

            if op == "1":
                self.actualizar_tabla_stock()
            elif op == "2":
                self.registrar_movimiento_consola("ENTREGA_TALLER")
            elif op == "3":
                self.registrar_movimiento_consola("DESPACHO_TIENDA")
            elif op == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
