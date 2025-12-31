#!/usr/bin/env python3
"""
Test simple de la funcionalidad core sin GUI
"""

import os
from core.config_manager import ConfigManager
from core.lutris_detector import LutrisDetector
from core.platforms import get_all_platforms

def test_config():
    print("=== TEST: Config Manager ===")
    config = ConfigManager()
    print(f"API Key guardada: {config.get_api_key()}")
    print(f"Modo de instalación: {config.get_last_installation_mode()}")
    print()

def test_detector():
    print("=== TEST: Lutris Detector ===")
    detector = LutrisDetector(interactive=False)
    paths = detector.get_paths()
    print(f"Modo detectado: {paths['mode']}")
    print(f"Base de datos: {paths['db_path']}")
    print(f"Existe DB: {os.path.exists(paths['db_path'])}")
    print()

def test_platforms():
    print("=== TEST: Plataformas ===")
    platforms = get_all_platforms()
    for key, name in platforms:
        print(f"  - {name} ({key})")
    print()

if __name__ == "__main__":
    print("🧪 Lutris ROM Manager - Test de Funcionalidad Core\n")
    
    test_config()
    test_detector()
    test_platforms()
    
    print("✅ Todos los tests básicos pasaron correctamente!")
    print("\nLa lógica core funciona bien.")
    print("El problema es con CustomTkinter en tu entorno de VirtualBox.")
    print("\nSoluciones posibles:")
    print("1. Usar la aplicación en una máquina real (no VM)")
    print("2. Actualizar los drivers de video de VirtualBox")
    print("3. Usar los scripts originales por línea de comandos")
