"""
controllers/ventas_controller.py
────────────────────────────────
Controlador de consola para Ventas adaptado al esquema real de base de datos.
"""

from models.ventas_model import VentasModel
from models.tiendas_model import TiendasModel
from models.inventario_model import InventarioModel
from utils.exceptions import ValidationError
from utils.validators import validate_required, validate_numeric
from utils.factura_pdf import generar_factura_pdf


class VentasController:

    def __init__(self, db, view=None):
        self.db = db
        self.view = view

        self.model = VentasModel(db)
        self.tiendas_model = TiendasModel(db)
        self.inventario_model = InventarioModel(db)

        self.carrito = []
        self.inventario_actual_tienda = []
        self.tienda_actual = ""

    def menu_consola(self):
        """Menú principal del módulo de Ventas en consola."""
        while True:
            print("\n=== MÓDULO DE VENTAS (CONSOLA) ===")
            if self.tienda_actual:
                print(f"Tienda activa: {self.tienda_actual} | Ítems en carrito: {len(self.carrito)}")
            else:
                print("Tienda activa: Ninguna | Ítems en carrito: 0")
            print("1. Seleccionar tienda y cargar inventario")
            print("2. Agregar producto al carrito")
            print("3. Quitar producto del carrito")
            print("4. Ver carrito actual")
            print("5. Procesar / Registrar venta")
            print("6. Ver historial de ventas")
            print("7. Ver detalle de una venta")
            print("8. Generar factura PDF de una venta")
            print("9. Ver tiendas disponibles")
            print("0. Volver al menú principal")

            op = input("Seleccione una opción: ").strip()

            if op == "1":
                self.seleccionar_tienda_y_cargar_inventario()
            elif op == "2":
                self.agregar_al_carrito()
            elif op == "3":
                self.quitar_del_carrito()
            elif op == "4":
                self.mostrar_carrito()
            elif op == "5":
                self.procesar_venta()
            elif op == "6":
                self.cargar_historial_ventas()
            elif op == "7":
                self.ver_detalle_venta()
            elif op == "8":
                self.generar_factura_seleccionada()
            elif op == "9":
                self.cargar_tiendas()
            elif op == "0":
                break
            else:
                print("[AVISO] Opción no válida.")

    def cargar_tiendas(self):
        try:
            tiendas = self.tiendas_model.get_all()
            print("\n--- TIENDAS DISPONIBLES ---")
            if not tiendas:
                print("No hay tiendas registradas.")
                return []
            for t in tiendas:
                print(t)
            return tiendas
        except Exception as e:
            print(f"[ERROR] No se pudieron cargar las tiendas: {e}")
            return []

    def cargar_historial_ventas(self):
        try:
            ventas = self.model.get_all()
            print("\n--- HISTORIAL DE VENTAS ---")
            if not ventas:
                print("No hay ventas registradas.")
                return ventas
            for v in ventas:
                print(v)
            return ventas
        except Exception as e:
            print(f"[ERROR] No se pudo cargar el historial de ventas: {e}")
            return []

    def seleccionar_tienda_y_cargar_inventario(self, cod_tienda=None):
        self.carrito = []
        self.mostrar_carrito()

        if not cod_tienda:
            self.cargar_tiendas()
            cod_tienda = input("Ingrese el código de la tienda: ").strip().upper()

        self.tienda_actual = cod_tienda
        if not cod_tienda:
            return []

        try:
            todos = self.inventario_model.get_all()
            self.inventario_actual_tienda = [row for row in todos if str(row[0]).upper() == cod_tienda]
            print(f"\n--- INVENTARIO TIENDA ({cod_tienda}) ---")
            if not self.inventario_actual_tienda:
                print("No hay artículos en el inventario de esta tienda.")
            else:
                for idx, row in enumerate(self.inventario_actual_tienda):
                    print(f"[{idx}] Prenda: {row[2]} - {row[3]} | Talla: {row[4]} | Color: {row[5]} | Stock: {row[6]} | Precio: {row[8]}")
            return self.inventario_actual_tienda
        except Exception as e:
            print(f"[ERROR] No se pudo cargar el inventario de la tienda: {e}")
            return []

    def mostrar_carrito(self):
        total = sum(float(item.get("subtotal", 0.0) or 0.0) for item in self.carrito)
        print("\n--- CARRITO DE COMPRA ---")
        if not self.carrito:
            print("El carrito está vacío.")
            print(f"TOTAL: $ {total:,.2f}")
            return total

        for idx, item in enumerate(self.carrito):
            print(
                f"[{idx}] {item['codigo_prenda']} - {item['nombre_prenda']} | "
                f"Talla: {item['talla']} | Color: {item['color']} | "
                f"Cant.: {item['cantidad']} | Precio: ${item['precio_unitario']:,.2f} | "
                f"Subtotal: ${item['subtotal']:,.2f}"
            )
        print(f"TOTAL: $ {total:,.2f}")
        if self.view and hasattr(self.view, "actualizar_carrito_ui"):
            self.view.actualizar_carrito_ui(self.carrito, total)
        return total

    def agregar_al_carrito(self, seleccion_idx=None, cant_str=None):
        try:
            if not self.inventario_actual_tienda:
                raise ValidationError("Primero cargue el inventario de una tienda.")

            if seleccion_idx is None:
                raw_idx = input("Seleccione el índice del artículo en inventario: ").strip()
                seleccion_idx = int(raw_idx)

            if seleccion_idx < 0 or seleccion_idx >= len(self.inventario_actual_tienda):
                raise ValidationError("Selección de inventario no válida.")

            if cant_str is None:
                cant_str = input("Cantidad a agregar: ").strip()

            ok_c, cantidad = validate_numeric(cant_str)
            if not ok_c or int(cantidad) <= 0:
                raise ValidationError("La cantidad debe ser un número entero mayor a cero.")

            inv_row = self.inventario_actual_tienda[seleccion_idx]
            cod_prenda = inv_row[2]
            nombre_prenda = inv_row[3]
            talla = inv_row[4]
            color = inv_row[5]
            stock_disponible = int(inv_row[6])
            precio_unitario = float(inv_row[8])

            cantidad_int = int(cantidad)

            cantidad_en_carrito = sum(
                item["cantidad"]
                for item in self.carrito
                if item["codigo_prenda"] == cod_prenda and item["talla"] == talla and item["color"] == color
            )

            if (cantidad_en_carrito + cantidad_int) > stock_disponible:
                raise ValidationError(
                    f"Stock insuficiente. Disponible: {stock_disponible}, Ya en carrito: {cantidad_en_carrito}."
                )

            subtotal = cantidad_int * precio_unitario

            existente = next(
                (
                    item
                    for item in self.carrito
                    if item["codigo_prenda"] == cod_prenda and item["talla"] == talla and item["color"] == color
                ),
                None,
            )
            if existente:
                existente["cantidad"] += cantidad_int
                existente["subtotal"] = existente["cantidad"] * precio_unitario
            else:
                self.carrito.append({
                    "codigo_prenda": cod_prenda,
                    "nombre_prenda": nombre_prenda,
                    "talla": talla,
                    "color": color,
                    "cantidad": cantidad_int,
                    "precio_unitario": precio_unitario,
                    "descuento": 0.00,
                    "subtotal": subtotal,
                })

            self.mostrar_carrito()
        except ValueError:
            print("[VALIDACIÓN] El índice debe ser un número entero.")
        except ValidationError as ve:
            print(f"[VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def quitar_del_carrito(self, idx=None):
        if not self.carrito:
            print("[AVISO] El carrito está vacío.")
            return
        self.mostrar_carrito()
        try:
            if idx is None:
                idx = int(input("Ingrese el índice del ítem a quitar: ").strip())
            if idx < 0 or idx >= len(self.carrito):
                raise ValidationError("Índice de carrito no válido.")
            eliminado = self.carrito.pop(idx)
            print(f"[INFO] Se eliminó '{eliminado['nombre_prenda']}' del carrito.")
            self.mostrar_carrito()
        except ValueError:
            print("[VALIDACIÓN] El índice debe ser un número entero.")
        except ValidationError as ve:
            print(f"[VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")

    def procesar_venta(self):
        try:
            if not self.carrito:
                raise ValidationError("El carrito está vacío. Agregue al menos un producto.")

            cod_tienda = (self.tienda_actual or input("Código de tienda: ").strip().upper())
            cliente = input("Cliente: ").strip()
            vendedor = input("Vendedor: ").strip()
            forma_pago = (input("Forma de pago [Efectivo]: ").strip() or "Efectivo")

            if not validate_required(cod_tienda) or not validate_required(cliente) or not validate_required(vendedor):
                raise ValidationError("La tienda, el cliente y el vendedor son obligatorios.")

            id_venta = self.model.registrar_venta(cod_tienda, cliente, vendedor, forma_pago, self.carrito)
            print(f"[ÉXITO] Venta registrada con N° de transacción: {id_venta}")

            self.carrito = []
            self.mostrar_carrito()
            self.cargar_historial_ventas()
            if cod_tienda:
                self.seleccionar_tienda_y_cargar_inventario(cod_tienda)
        except ValidationError as ve:
            print(f"[VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] No se pudo procesar la venta: {e}")

    def ver_detalle_venta(self, id_venta=None):
        try:
            if id_venta is None:
                id_venta = input("Ingrese el N° de venta (ID): ").strip()
            if not validate_required(id_venta):
                raise ValidationError("Debe ingresar un ID de venta.")

            detalles = self.model.get_detalle(id_venta) if hasattr(self.model, "get_detalle") else []
            print(f"\n--- DETALLE DE VENTA #{id_venta} ---")
            if not detalles:
                print("No hay detalles registrados para esta venta.")
                return []
            for d in detalles:
                print(d)
            return detalles
        except ValidationError as ve:
            print(f"[VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] {e}")
            return []

    def generar_factura_seleccionada(self, id_venta=None):
        try:
            if id_venta is None:
                id_venta = input("Ingrese el N° de venta para generar la factura PDF: ").strip()
            if not validate_required(id_venta):
                raise ValidationError("Debe ingresar un ID de venta.")

            ruta_pdf = generar_factura_pdf(self.db, id_venta)
            print(f"[ÉXITO] Factura generada en: {ruta_pdf}")
            return ruta_pdf
        except ValidationError as ve:
            print(f"[VALIDACIÓN] {ve}")
        except Exception as e:
            print(f"[ERROR] No se pudo generar la factura PDF: {e}")
            return None
