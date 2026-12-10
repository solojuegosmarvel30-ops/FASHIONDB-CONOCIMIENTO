"""
utils/factura_pdf.py
────────────────────
Generador de Facturas de Venta Legales con NIT, IVA y Desglose Tributario (Colombia).
"""

import os
import webbrowser
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT


def generar_factura_pdf(venta_header, detalles):
    """
    Genera un PDF de factura legal con NIT, IVA (19%) y subtotales discriminados,
    lo guarda en la carpeta 'facturas/' y lo abre automáticamente.

    venta_header: tupla (numero_transaccion, fecha_hora, codigo_tienda, nombre_tienda, cliente, vendedor, forma_pago, total, tipo_comprobante)
    detalles: lista de tuplas (numero_transaccion, codigo_prenda, nombre_prenda, talla, color, cantidad, precio_unitario, descuento, subtotal)
    """
    carpeta = "facturas"
    os.makedirs(carpeta, exist_ok=True)

    try:
        num_tx = int(venta_header[0])
    except (ValueError, TypeError):
        num_tx = 0

    ruta_pdf = os.path.abspath(os.path.join(carpeta, f"Factura_Legal_FashionDB_{num_tx}.pdf"))

    doc = SimpleDocTemplate(ruta_pdf, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    elementos = []
    estilos = getSampleStyleSheet()

    # Estilos profesionales
    estilo_titulo = ParagraphStyle(
        "TituloEmpresa",
        parent=estilos["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#0F172A"),
        alignment=TA_CENTER,
        spaceAfter=2
    )
    estilo_nit = ParagraphStyle(
        "NitEmpresa",
        parent=estilos["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#334155"),
        alignment=TA_CENTER,
        spaceAfter=12
    )
    estilo_subtitulo = ParagraphStyle(
        "Subtitulo",
        parent=estilos["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=16
    )
    estilo_totales = ParagraphStyle(
        "BloqueTotales",
        parent=estilos["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#0F172A"),
        alignment=TA_RIGHT,
        leading=14
    )

    # 1. Encabezado Legal con NIT
    elementos.append(Paragraph("FASHIONDB STUDIO S.A.S.", estilo_titulo))
    elementos.append(Paragraph("<b>NIT:</b> 900.876.543-1 — Régimen Común", estilo_nit))

    tipo_comp = venta_header[8] if len(venta_header) > 8 and venta_header[8] else "FACTURA ELECTRÓNICA DE VENTA"
    elementos.append(Paragraph(f"<b>{tipo_comp}</b> N° FDB-{num_tx:06d}", estilo_subtitulo))

    # 2. Datos Generales de la Transacción y Cliente
    info_factura = [
        ["Sucursal:", f"{venta_header[2]} - {venta_header[3]}", "Fecha y Hora:", str(venta_header[1])],
        ["Cliente:", str(venta_header[4]), "Vendedor:", str(venta_header[5])],
        ["Forma de Pago:", str(venta_header[6]), "Medio de Pago:", "Contado / Electrónico"]
    ]
    tabla_info = Table(info_factura, colWidths=[90, 190, 90, 160])
    tabla_info.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F8FAFC")),
        ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#F8FAFC")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    elementos.append(tabla_info)
    elementos.append(Spacer(1, 14))

    # 3. Tabla de Productos con IVA Discriminado (19%)
    data_productos = [["Cód.", "Descripción Prenda", "Talla", "Color", "Cant.", "V. Unitario", "Desc.", "Subtotal"]]

    subtotal_acumulado = 0.0

    for det in detalles:
        sub_item = float(det[8])
        subtotal_acumulado += sub_item
        data_productos.append([
            str(det[1]),
            str(det[2]),
            str(det[3]),
            str(det[4]),
            str(det[5]),
            f"${float(det[6]):,.2f}",
            f"${float(det[7] or 0):,.2f}",
            f"${sub_item:,.2f}"
        ])

    tabla_prod = Table(data_productos, colWidths=[50, 150, 45, 60, 40, 65, 45, 75])
    tabla_prod.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ALIGN", (2, 0), (4, -1), "CENTER"),
        ("ALIGN", (5, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    elementos.append(tabla_prod)
    elementos.append(Spacer(1, 10))

    # 4. Cálculos Tributarios (Base Gravable, IVA 19% y Total)
    try:
        total_venta = float(venta_header[7])
    except (ValueError, TypeError):
        total_venta = subtotal_acumulado

    # Cálculo fiscal estándar en Colombia (IVA incluido o discriminado)
    base_gravable = total_venta / 1.19
    iva_19 = total_venta - base_gravable

    texto_totales = (
        f"<b>Base Gravable:</b> $ {base_gravable:,.2f} COP<br/>"
        f"<b>IVA (19%):</b> $ {iva_19:,.2f} COP<br/>"
        f"<b>TOTAL A PAGAR:</b> <font size=12 color='#0F172A'><b>$ {total_venta:,.2f} COP</b></font>"
    )

    tabla_totales = Table([[Paragraph(texto_totales, estilo_totales)]], colWidths=[530])
    tabla_totales.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
        ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    elementos.append(tabla_totales)

    elementos.append(Spacer(1, 15))
    elementos.append(Paragraph("Resolución DIAN N° 18764000001 del 2026/01/01 Autoriza facturación del FDB-000001 al FDB-500000. Responsables de IVA.", estilo_subtitulo))
    elementos.append(Paragraph("¡Gracias por su compra en FashionDB Studio!", estilo_subtitulo))

    # Construir y abrir PDF
    doc.build(elementos)
    webbrowser.open(f"file://{ruta_pdf}")
    return ruta_pdf