"""
views/tiendas_view.py
─────────────────────
Vista de consola para Tiendas: captura de datos, listado, ordenamiento
y cálculo dinámico de totales de sucursales y capacidad.
"""


class TiendasView:

    CAMPOS = [
        ("codigo_tienda", "Código Tienda"),
        ("nombre", "Nombre"),
        ("ubicacion", "Ubicación / CC"),
        ("tamano_m2", "Tamaño (m²)"),
        ("fecha_apertura", "Apertura (AAAA-MM-DD)"),
        ("horario", "Horario"),
        ("responsable", "Responsable"),
        ("numero_empleados", "N° Empleados"),
        ("ventas_promedio_mensuales", "Ventas Prom. Mes"),
        ("capacidad_almacenamiento", "Cap. Almacén"),
    ]

    def __init__(self, controller=None):
        self.controller = controller
        self._ultimo_formulario = {}
        self._filas = []

    def mostrar_titulo(self):
        print("\n=== GESTIÓN DE TIENDAS Y SUCURSALES ===")

    def calcular_totales(self, rows=None):
        items = rows if rows is not None else self._filas
        total_items = len(items)
        suma_capacidad = 0

        for valores in items:
            if isinstance(valores, (list, tuple)) and len(valores) > 9:
                try:
                    suma_capacidad += int(float(str(valores[9]).replace(",", "").strip()))
                except ValueError:
                    pass

        return total_items, suma_capacidad

    def mostrar_totales(self, rows=None):
        total_items, suma_capacidad = self.calcular_totales(rows)
        print("\n--- RESUMEN DE SUCURSALES ---")
        print(f"Total Sucursales: {total_items} | Capacidad Total: {suma_capacidad:,} uds")

    def mostrar_tiendas(self, rows=None):
        items = rows if rows is not None else self._filas
        print("\n--- LISTADO DE TIENDAS ---")
        if not items:
            print("No hay tiendas registradas.")
            self.mostrar_totales([])
            return

        for idx, row in enumerate(items):
            print(f"[{idx}] {row}")
        self.mostrar_totales(items)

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

    def solicitar_datos_formulario(self, datos_actuales=None, incluir_codigo=True):
        actual = datos_actuales or {}
        datos = {}

        alias_map = {
            "codigo_tienda": "codigo",
            "tamano_m2": "tamano",
            "fecha_apertura": "apertura",
            "numero_empleados": "empleados",
            "ventas_promedio_mensuales": "ventas",
            "capacidad_almacenamiento": "capacidad",
        }

        for clave, etiqueta in self.CAMPOS:
            if clave == "codigo_tienda" and not incluir_codigo:
                datos[clave] = str(actual.get(clave, actual.get("codigo", "")) or "").strip()
                continue

            val_def = actual.get(clave)
            if val_def is None and clave in alias_map:
                val_def = actual.get(alias_map[clave], "")

            texto_def = "" if val_def is None or str(val_def).lower() == "none" else str(val_def).strip()
            if texto_def:
                captura = input(f"{etiqueta} [{texto_def}]: ").strip()
                datos[clave] = captura if captura else texto_def
            else:
                datos[clave] = input(f"{etiqueta}: ").strip()

        self._ultimo_formulario = dict(datos)
        return datos

    def get_form_data(self):
        return dict(self._ultimo_formulario)

    def set_form_data(self, data):
        alias_map = {
            "codigo_tienda": "codigo",
            "tamano_m2": "tamano",
            "fecha_apertura": "apertura",
            "numero_empleados": "empleados",
            "ventas_promedio_mensuales": "ventas",
            "capacidad_almacenamiento": "capacidad",
        }
        if isinstance(data, dict):
            form = {}
            for clave, _ in self.CAMPOS:
                valor = data.get(clave)
                if valor is None and clave in alias_map:
                    valor = data.get(alias_map[clave], "")
                texto = "" if valor is None or str(valor).lower() == "none" else str(valor)
                form[clave] = texto
            self._ultimo_formulario = form
        elif isinstance(data, (list, tuple)):
            self._ultimo_formulario = {
                clave: (str(data[i]) if i < len(data) and data[i] is not None and str(data[i]).lower() != "none" else "")
                for i, (clave, _) in enumerate(self.CAMPOS)
            }

    def clear_form(self):
        self._ultimo_formulario = {}

    def set_tree_data(self, rows):
        self._filas = [tuple(r) if isinstance(r, (list, tuple)) else r for r in (rows or [])]

    def get_selected_tree_values(self):
        if not self._filas:
            return None
        self.mostrar_tiendas(self._filas)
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
        print("1. Listar tiendas y totales")
        print("2. Guardar tienda")
        print("3. Actualizar tienda")
        print("4. Eliminar tienda")
        print("5. Buscar tienda")
        print("6. Ordenar listado")
        print("7. Limpiar formulario")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
