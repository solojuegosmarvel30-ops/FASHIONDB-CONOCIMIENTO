"""
controllers/insumo_controller.py
──────────────────────────────────
Controlador de consola para el módulo de Insumos y Proveedores (Materias Primas y Avíos).
"""

from models.insumo_model import InsumoModel
from models.auth_model import AuthModel


class InsumoController:

    def __init__(self, db, view=None, usuario_actual="admin"):
        self.db = db
        self.view = view
        self.usuario_actual = usuario_actual
        self.model = InsumoModel(db)
        self.auth_model = AuthModel(db)
        self.proveedores_dict = {}

    def cargar_proveedores(self):
        """Carga los proveedores activos y los muestra en consola."""
        proveedores = self.model.listar_proveedores()
        self.proveedores_dict = {p[1]: p[0] for p in proveedores}
        print("\n--- PROVEEDORES DISPONIBLES ---")
        if not proveedores:
            print("No hay proveedores registrados.")
        else:
            for p in proveedores:
                print(f"ID: {p[0]} | Empresa: {p[1]}")
        return proveedores

    def actualizar_tabla(self):
        """Lista los insumos en consola indicando alertas de stock bajo."""
        insumos = self.model.listar_insumos()
        print("\n--- LISTADO DE INSUMOS ---")
        if not insumos:
            print("No hay insumos registrados.")
            return []

        for ins in insumos:
            id_insumo = ins[0]
            codigo = ins[1]
            nombre = ins[3]
            categoria = ins[4]
            material = ins[5] if ins[5] else "N/A"
            unidad = ins[6]
            stock_actual = float(ins[7]) if ins[7] is not None else 0.0
            stock_minimo = float(ins[8]) if ins[8] is not None else 0.0
            costo = f"${float(ins[9]):,.2f}" if ins[9] is not None else "$0.00"
            proveedor = ins[10] if ins[10] else "Sin Proveedor"
            alerta = " [STOCK BAJO]" if stock_actual <= stock_minimo else ""

            print(
                f"ID: {id_insumo} | Código: {codigo} | Nombre: {nombre} | "
                f"Categoría: {categoria} | Material: {material} | Unidad: {unidad} | "
                f"Stock: {stock_actual:.2f} (Mín: {stock_minimo:.2f}){alerta} | "
                f"Costo: {costo} | Proveedor: {proveedor}"
            )
        return insumos

    def guardar_insumo_desde_consola(self, id_editar=0):
        """Solicita los datos por consola y registra o actualiza un insumo."""
        insumo_actual = None
        if id_editar:
            insumos = self.model.listar_insumos()
            insumo_actual = next((i for i in insumos if str(i[0]) == str(id_editar)), None)
            if not insumo_actual:
                print(f"[AVISO] No se encontró un insumo con ID {id_editar}.")
                return

        self.cargar_proveedores()

        id_insumo = int(id_editar) if id_editar else 0
        codigo = input(f"Código [{insumo_actual[1] if insumo_actual else ''}]: ").strip() or (
            insumo_actual[1] if insumo_actual else ""
        )
        codigo_barras_def = insumo_actual[2] if insumo_actual and insumo_actual[2] else ""
        codigo_barras = input(f"Código de barras [{codigo_barras_def}]: ").strip()
        if not codigo_barras:
            codigo_barras = codigo_barras_def or None

        nombre = input(f"Nombre [{insumo_actual[3] if insumo_actual else ''}]: ").strip() or (
            insumo_actual[3] if insumo_actual else ""
        )
        categoria = input(f"Categoría [{insumo_actual[4] if insumo_actual else ''}]: ").strip() or (
            insumo_actual[4] if insumo_actual else ""
        )

        mat_def = insumo_actual[5] if insumo_actual and insumo_actual[5] else ""
        tipo_material = input(f"Tipo de material [{mat_def}]: ").strip()
        if not tipo_material:
            tipo_material = mat_def or None

        unidad_medida = input(f"Unidad de medida [{insumo_actual[6] if insumo_actual else ''}]: ").strip() or (
            insumo_actual[6] if insumo_actual else ""
        )

        if not codigo or not nombre or not categoria or not unidad_medida:
            print("[AVISO] Campos Incompletos: Código, Nombre, Categoría y Unidad son obligatorios.")
            return

        stock_act_def = str(insumo_actual[7]) if insumo_actual and insumo_actual[7] is not None else "0"
        stock_min_def = str(insumo_actual[8]) if insumo_actual and insumo_actual[8] is not None else "0"
        costo_def = str(insumo_actual[9]) if insumo_actual and insumo_actual[9] is not None else "0"

        try:
            stock_actual = float(input(f"Stock actual [{stock_act_def}]: ").strip() or stock_act_def)
            stock_minimo = float(input(f"Stock mínimo [{stock_min_def}]: ").strip() or stock_min_def)
            costo_unitario = float(input(f"Costo unitario [{costo_def}]: ").strip() or costo_def)
        except ValueError:
            print("[ERROR DE FORMATO] Stock y Costo deben ser valores numéricos válidos.")
            return

        raw_prov = input("ID del proveedor (Enter para ninguno): ").strip()
        id_proveedor = None
        if raw_prov:
            try:
                id_proveedor = int(raw_prov)
            except ValueError:
                print("[AVISO] El ID de proveedor debe ser numérico; se guardará sin proveedor.")
        elif insumo_actual and len(insumo_actual) > 11:
            id_proveedor = insumo_actual[11]

        obs_def = insumo_actual[12] if insumo_actual and len(insumo_actual) > 12 and insumo_actual[12] else ""
        observaciones = input(f"Observaciones [{obs_def}]: ").strip()
        if not observaciones:
            observaciones = obs_def or None

        datos = (
            id_insumo,
            codigo,
            codigo_barras,
            nombre,
            categoria,
            tipo_material,
            unidad_medida,
            stock_actual,
            stock_minimo,
            costo_unitario,
            id_proveedor,
            observaciones,
        )

        exito, mensaje = self.model.guardar_insumo(datos)
        if exito:
            print(f"[ÉXITO] {mensaje}")
            accion = "REGISTRAR INSUMO" if id_insumo == 0 else "ACTUALIZAR INSUMO"
            self.auth_model.registrar_log(
                self.usuario_actual,
                "INSUMOS",
                accion,
                f"Se guardó el insumo código {codigo} ({nombre}).",
            )
            self.actualizar_tabla()
        else:
            print(f"[ERROR] No se pudo guardar el insumo:\n{mensaje}")

    def eliminar_insumo_seleccionado(self):
        """Realiza la baja lógica de un insumo seleccionado en consola."""
        insumos = self.actualizar_tabla()
        if not insumos:
            return

        raw_id = input("\nIngrese el ID del insumo a dar de baja: ").strip()
        try:
            id_insumo = int(raw_id)
        except ValueError:
            print("[AVISO] El ID debe ser un número entero.")
            return

        encontrado = next((i for i in insumos if i[0] == id_insumo), None)
        if not encontrado:
            print(f"[AVISO] No se encontró un insumo con ID {id_insumo}.")
            return

        nombre_insumo = encontrado[3]
        confirmar = input(f"¿Está seguro que desea dar de baja el insumo '{nombre_insumo}'? (s/n): ").strip().lower()
        if confirmar in ("s", "si", "sí"):
            exito, mensaje = self.model.eliminar_insumo(id_insumo)
            if exito:
                print(f"[ÉXITO] {mensaje}")
                self.auth_model.registrar_log(
                    self.usuario_actual,
                    "INSUMOS",
                    "BAJA INSUMO",
                    f"Se dio de baja el insumo ID {id_insumo} ({nombre_insumo}).",
                )
                self.actualizar_tabla()
            else:
                print(f"[ERROR] No se pudo eliminar: {mensaje}")
        else:
            print("Operación cancelada.")

    def menu_consola(self):
        while True:
            print("\n=== MÓDULO DE INSUMOS Y PROVEEDORES (CONSOLA) ===")
            print("1. Listar insumos")
            print("2. Registrar nuevo insumo")
            print("3. Actualizar insumo existente")
            print("4. Dar de baja insumo")
            print("5. Ver proveedores")
            print("0. Volver")
            op = input("Opción: ").strip()

            if op == "1":
                self.actualizar_tabla()
            elif op == "2":
                self.guardar_insumo_desde_consola(id_editar=0)
            elif op == "3":
                self.actualizar_tabla()
                raw_id = input("Ingrese el ID del insumo a editar: ").strip()
                if raw_id.isdigit():
                    self.guardar_insumo_desde_consola(id_editar=int(raw_id))
                else:
                    print("[AVISO] ID inválido.")
            elif op == "4":
                self.eliminar_insumo_seleccionado()
            elif op == "5":
                self.cargar_proveedores()
            elif op == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
