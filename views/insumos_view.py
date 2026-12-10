"""
views/insumos_view.py
─────────────────────
Vista de consola para el módulo de Insumos y Proveedores (Materias Primas y Avíos).
"""


class InsumosView:

    def __init__(self, controller=None):
        self.controller = controller
        self._ultimo_formulario = {}

    def mostrar_titulo(self):
        print("\n=== GESTIÓN DE INSUMOS Y MATERIAS PRIMAS ===")

    def mostrar_proveedores(self, proveedores):
        print("\n--- PROVEEDORES DISPONIBLES ---")
        if not proveedores:
            print("No hay proveedores registrados.")
            return
        for p in proveedores:
            print(f"ID: {p[0]} | Empresa: {p[1]}")

    def mostrar_insumos(self, insumos):
        print("\n--- LISTADO DE INSUMOS ---")
        if not insumos:
            print("No hay insumos registrados.")
            return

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
                f"Stock: {stock_actual:.2f} | Mínimo: {stock_minimo:.2f}{alerta} | "
                f"Costo ($): {costo} | Proveedor: {proveedor}"
            )

    def solicitar_datos_formulario(self, datos_actuales=None, proveedores=None):
        actual = datos_actuales or {}
        if proveedores:
            self.mostrar_proveedores(proveedores)

        id_def = str(actual.get("id_insumo", actual.get("id", "")) or "").strip()
        cod_def = str(actual.get("codigo", "") or "").strip()
        barras_def = str(actual.get("codigo_barras", "") or "").strip()
        nom_def = str(actual.get("nombre", "") or "").strip()
        cat_def = str(actual.get("categoria", "") or "").strip()
        mat_def = str(actual.get("tipo_material", "") or "").strip()
        uni_def = str(actual.get("unidad_medida", actual.get("unidad", "")) or "").strip()
        stk_act_def = str(actual.get("stock_actual", "0.00") if actual.get("stock_actual") is not None else "0.00").strip()
        stk_min_def = str(actual.get("stock_minimo", "0.00") if actual.get("stock_minimo") is not None else "0.00").strip()
        cos_def = str(actual.get("costo_unitario", actual.get("costo", "0.00")) if actual.get("costo_unitario", actual.get("costo")) is not None else "0.00").strip()
        prov_def = str(actual.get("id_proveedor", actual.get("proveedor", "")) or "").strip()
        obs_def = str(actual.get("observaciones", "") or "").strip()

        codigo = input(f"Código Interno [{cod_def}]: ").strip() if cod_def else input("Código Interno: ").strip()
        codigo = codigo or cod_def

        raw_barras = input(f"Código de Barras / SKU [{barras_def}]: ").strip() if barras_def else input("Código de Barras / SKU (opcional): ").strip()
        codigo_barras = raw_barras or (barras_def or None)

        nombre = input(f"Nombre del Insumo [{nom_def}]: ").strip() if nom_def else input("Nombre del Insumo: ").strip()
        nombre = nombre or nom_def

        categoria = input(f"Categoría [{cat_def}]: ").strip() if cat_def else input("Categoría: ").strip()
        categoria = categoria or cat_def

        raw_mat = input(f"Tipo de Material / Composición [{mat_def}]: ").strip() if mat_def else input("Tipo de Material / Composición (opcional): ").strip()
        tipo_material = raw_mat or (mat_def or None)

        unidad = input(f"Unidad de Medida [{uni_def}]: ").strip() if uni_def else input("Unidad de Medida: ").strip()
        unidad = unidad or uni_def

        stock_actual = input(f"Stock Actual [{stk_act_def}]: ").strip() or stk_act_def
        stock_minimo = input(f"Stock Mínimo [{stk_min_def}]: ").strip() or stk_min_def
        costo = input(f"Costo Unitario ($) [{cos_def}]: ").strip() or cos_def

        raw_prov = input(f"ID o nombre de Proveedor [{prov_def}]: ").strip() if prov_def else input("ID o nombre de Proveedor (opcional): ").strip()
        proveedor_val = raw_prov or prov_def

        raw_obs = input(f"Observaciones / Notas [{obs_def}]: ").strip() if obs_def else input("Observaciones / Notas (opcional): ").strip()
        observaciones = raw_obs or (obs_def or None)

        form = {
            "id_insumo": id_def,
            "codigo": codigo,
            "codigo_barras": codigo_barras,
            "nombre": nombre,
            "categoria": categoria,
            "tipo_material": tipo_material,
            "unidad_medida": unidad,
            "stock_actual": stock_actual,
            "stock_minimo": stock_minimo,
            "costo_unitario": costo,
            "id_proveedor": proveedor_val,
            "observaciones": observaciones,
        }
        self._ultimo_formulario = dict(form)
        return form

    def get_form_data(self):
        return dict(self._ultimo_formulario)

    def limpiar_formulario(self):
        self._ultimo_formulario = {}

    def solicitar_id_insumo(self, accion="editar"):
        return input(f"\nIngrese el ID del insumo a {accion}: ").strip()

    def confirmar_accion(self, mensaje):
        resp = input(f"{mensaje} (s/n): ").strip().lower()
        return resp in ("s", "si", "sí")

    def mostrar_mensaje(self, mensaje):
        print(f"[INFO] {mensaje}")

    def mostrar_error(self, mensaje):
        print(f"[ERROR] {mensaje}")

    def mostrar_menu(self):
        self.mostrar_titulo()
        print("1. Listar insumos")
        print("2. Guardar / Registrar insumo")
        print("3. Cargar insumo para editar")
        print("4. Dar de baja insumo")
        print("5. Ver proveedores")
        print("6. Limpiar formulario")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
