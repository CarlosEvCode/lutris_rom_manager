#!/usr/bin/env python3
"""
Lutris ROM Manager
Aplicación para gestionar ROMs y metadatos en Lutris

Autor: Carlos
Versión: 1.0.0
"""

import sys
from gui.main_window import run_app

if __name__ == "__main__":
    try:
        run_app()
    except KeyboardInterrupt:
        print("\n👋 Aplicación cerrada por el usuario")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error fatal: {e}")
        sys.exit(1)
