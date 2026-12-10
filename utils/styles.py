"""
utils/styles.py
───────────────
Configuración de estilos globales (Tema Modo Oscuro Ejecutivo / Azul Profundo con parches de visibilidad).
"""

import tkinter as tk
from tkinter import ttk

def aplicar_estilo_moda(root):
    style = ttk.Style()

    if 'clam' in style.theme_names():
        style.theme_use('clam')

    # Paleta de colores: Azul Profundo / Modo Oscuro Ejecutivo
    COLOR_BG_GENERAL = "#0F172A"      # Azul noche muy oscuro (fondo general que descansa la vista)
    COLOR_CARD = "#1E293B"            # Azul pizarra oscuro para tarjetas y formularios
    COLOR_TEXTO_OSCURO = "#F8FAFC"    # Texto blanco claro de alta legibilidad
    COLOR_PRIMARIO = "#D97706"        # Botones (Ámbar/Dorado de alto contraste)
    COLOR_HOVER = "#B45309"           # Hover de botones
    COLOR_SELECCION = "#334155"       # Selección en tablas

    # Configurar el fondo de la ventana principal
    try:
        root.configure(bg=COLOR_BG_GENERAL)
    except Exception:
        pass

    # Estilo global por defecto para ttk
    style.configure('.',
        background=COLOR_BG_GENERAL,
        foreground=COLOR_TEXTO_OSCURO,
        font=("Segoe UI", 10)
    )

    # Contenedores y Tarjetas
    style.configure("TFrame", background=COLOR_BG_GENERAL)
    style.configure("TLabelframe", background=COLOR_CARD, borderwidth=1, relief="solid")
    style.configure("TLabelframe.Label",
        font=("Segoe UI", 11, "bold"),
        foreground="#38BDF8", # Cian sutil elegante
        background=COLOR_CARD
    )

    # Etiquetas (Labels) por defecto
    style.configure("TLabel", background=COLOR_CARD, foreground=COLOR_TEXTO_OSCURO)

    # --- PARCHE INTELIGENTE PARA LA PREVISUALIZACIÓN DE FOTO ---
    # Adapta automáticamente cualquier etiqueta con fondo claro (como 'Sin Imagen') al modo oscuro
    original_label_init = ttk.Label.__init__
    def custom_label_init(self, master=None, **kwargs):
        if 'background' in kwargs and kwargs['background'] in ('#f0f0f0', '#FFFFFF', 'white', '#FAFAFC'):
            kwargs['background'] = '#0F172A'
            kwargs['foreground'] = '#38BDF8'
        original_label_init(self, master, **kwargs)
    ttk.Label.__init__ = custom_label_init

    # Campos de entrada de texto (Entry)
    style.configure(
        "TEntry",
        fieldbackground="#0F172A",
        foreground="#F8FAFC",
        insertcolor="#F8FAFC",
        borderwidth=1,
        relief="solid"
    )

    # Botones principales (Alto contraste sobre el azul)
    style.configure(
        "TButton",
        font=("Segoe UI", 10, "bold"),
        background=COLOR_PRIMARIO,
        foreground="#FFFFFF",
        borderwidth=0,
        focuscolor="none",
        padding=6
    )
    style.map(
        "TButton",
        background=[("active", COLOR_HOVER), ("pressed", "#92400E")],
        foreground=[("active", "#FFFFFF")]
    )

    # Tablas (Treeview)
    style.configure(
        "Treeview",
        background=COLOR_CARD,
        foreground=COLOR_TEXTO_OSCURO,
        rowheight=28,
        fieldbackground=COLOR_CARD,
        font=("Segoe UI", 10)
    )
    style.configure(
        "Treeview.Heading",
        background="#0F172A",
        foreground="#38BDF8",
        font=("Segoe UI", 10, "bold"),
        relief="flat"
    )
    style.map(
        "Treeview",
        background=[("selected", COLOR_SELECCION)],
        foreground=[("selected", "#FFFFFF")]
    )

    # Pestañas superiores (Notebook)
    style.configure("TNotebook", background=COLOR_BG_GENERAL, borderwidth=0)
    style.configure("TNotebook.Tab",
        font=("Segoe UI", 10, "bold"),
        padding=[14, 8],
        background="#1E293B",
        foreground="#94A3B8"
    )
    style.map("TNotebook.Tab",
        background=[("selected", COLOR_CARD)],
        foreground=[("selected", "#38BDF8")]
    )