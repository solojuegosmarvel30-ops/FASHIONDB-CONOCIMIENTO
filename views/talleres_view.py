"""
views/talleres_view.py
──────────────────────
Vista de consola para Talleres: captura de datos, listado, ordenamiento
y cálculo dinámico de capacidad de producción.
"""


class TalleresView:

    CAMPOS = [
        ("codigo_taller", "Código Taller"),
        ("nombre", "Nombre"),
        ("direccion", "Dirección"),
        ("telefono", "Teléfono"),
        ("correo_electronico", "Correo Electrónico"),
        ("contacto_principal", "Contacto Principal"),
        ("especialidad", "Especialidad"),
        ("capacidad_produccion", "Capacidad Prod."),
        ("calidad_habitual", "Calidad Habitual"),
        ("condiciones_contractuales", "Condiciones Contr."),
    ]

    def __init__(self, controller=None):
        self.controller = controller
        self._ultimo_formulario = {}
        self._filas = []

    def mostrar_titulo(self):
        print("\n=== GESTIÓN DE TALLERES DE CONFECCIÓN ===")

    def calcular_totales(self, rows=None):
        items = rows if rows is not None else self._filas
        total_items = len(items)
        suma_capacidad = 0

        for valores in items:
            if isinstance(valores, (list, tuple)) and len(valores) > 7:
                try:
                    suma_capacidad += int(float(str(valores[7]).replace(",", "").strip()))
                except ValueError:
                    pass

        return total_items, suma_capacidad

    def mostrar_totales(self, rows=None):
        total_items, suma_capacidad = self.calcular_totales(rows)
        print("\n--- RESUMEN DE CAPACIDAD INSTALADA ---")
        print(f"Total Talleres: {total_items} | Capacidad Total Mensual: {suma_capacidad:,} prendas")

    def mostrar_talleres(self, rows=None):
        items = rows if rows is not None else self._filas
        print("\n--- LISTADO DE TALLERES ---")
        if not items:
            print("No hay talleres registrados.")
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

        for clave, etiqueta in self.CAMPOS:
            if clave == "codigo_taller" and not incluir_codigo:
                datos[clave] = str(actual.get(clave, actual.get("codigo", "")) or "").strip()
                continue

            val_def = actual.get(clave)
            if val_def is None and clave == "codigo_taller":
                val_def = actual.get("codigo", "")
            elif val_def is None and clave == "correo_electronico":
                val_def = actual.get("correo", "")
            elif val_def is None and clave == "contacto_principal":
                val_def = actual.get("contacto", "")
            elif val_def is None and clave == "capacidad_produccion":
                val_def = actual.get("capacidad", "")
            elif val_def is None and clave == "calidad_habitual":
                val_def = actual.get("calidad", "")
            elif val_def is None and clave == "condiciones_contractuales":
                val_def = actual.get("condiciones", "")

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
        if isinstance(data, dict):
            form = {}
            for clave, _ in self.CAMPOS:
                valor = data.get(clave)
                if valor is None:
                    alias_map = {
                        "codigo_taller": "codigo",
                        "correo_electronico": "correo",
                        "contacto_principal": "contacto",
                        "capacidad_produccion": "capacidad",
                        "calidad_habitual": "calidad",
                        "condiciones_contractuales": "condiciones",
                    }
                    alias = alias_map.get(clave)
                    if alias:
                        valor = data.get(alias, "")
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
        self.mostrar_talleres(self._filas)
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
        print("1. Listar talleres y capacidad")
        print("2. Guardar taller")
        print("3. Actualizar taller")
        print("4. Eliminar taller")
        print("5. Buscar taller")
        print("6. Ordenar listado")
        print("7. Limpiar formulario")
        print("0. Volver")
        return input("Seleccione una opción: ").strip()
