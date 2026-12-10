"""
main.py
───────
FashionDB — Sistema de Gestión de Moda con arquitectura MVC
Consola + MySQL

Modelos, vistas y controladores separados en capas:

  models/      - acceso a datos vía Stored Procedures y consultas (sin Tkinter)
  views/       - interacción por consola con input() y print() (sin Tkinter)
  controllers/ - validación + orquestación modelo↔vista (sin SQL directo)

BD: fashiondb
"""

from config import DB_CONFIG
from controllers.main_controller import MainController

if __name__ == "__main__":
    app = MainController(DB_CONFIG)
    app.run()
