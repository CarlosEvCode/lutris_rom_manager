#!/usr/bin/env python3
"""
Test del scanner de MAME
"""
import sys
sys.path.insert(0, '.')

from platforms.mame.scanner import MAMEScanner

def test_scanner():
    import os
    
    mame_path = "/home/carlos/AppImages/mame_arcade_emulator.appimage"
    rom_folder = "/home/carlos/Descargas/Carpeta nueva/roms/mame/"
    
    if not os.path.exists(mame_path):
        print(f"❌ MAME AppImage no encontrado en: {mame_path}")
        return
    
    if not os.path.exists(rom_folder):
        print(f"❌ Carpeta de ROMs no encontrada en: {rom_folder}")
        return
    
    print("="*60)
    print("TEST: MAME Scanner")
    print("="*60)
    
    scanner = MAMEScanner(mame_path)
    
    # Escanear ROMs reales
    print(f"\n📁 Escaneando ROMs en: {rom_folder}")
    game_map = scanner.scan_roms(rom_folder)
    
    print(f"\n✅ ROMs encontradas: {len(game_map)}\n")
    
    for slug, name in game_map.items():
        print(f"   {slug:20} -> {name}")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    try:
        test_scanner()
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
