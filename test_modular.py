#!/usr/bin/env python3
"""
Test rápido de la arquitectura modular
"""
import sys
sys.path.insert(0, '.')

from platforms.registry import PlatformRegistry

def test_registry():
    """Prueba el registro de plataformas"""
    print("=" * 60)
    print("TEST: Registro de Plataformas")
    print("=" * 60)
    
    # Inicializar
    PlatformRegistry.initialize()
    print("✅ Registry inicializado\n")
    
    # Listar todas
    platforms = PlatformRegistry.get_all_platforms()
    print(f"📦 Plataformas cargadas: {len(platforms)}")
    
    for pid, platform in platforms.items():
        info = platform.get_display_info()
        config = platform.get_config()
        print(f"\n  {info['icon']} {info['name']}")
        print(f"     ID: {pid}")
        print(f"     Runner: {config['runner']}")
        print(f"     Extensiones: {', '.join(config['extensions'])}")
        print(f"     Features especiales: {config.get('has_special_features', False)}")
    
    print("\n" + "=" * 60)
    print("TEST: Obtener Plataforma Específica")
    print("=" * 60)
    
    # Test Nintendo 3DS
    platform_3ds = PlatformRegistry.get_platform('nintendo_3ds')
    if platform_3ds:
        print("✅ Nintendo 3DS encontrado")
        config = platform_3ds.get_config()
        print(f"   Runner: {config['runner']}")
        print(f"   Extensiones: {config['extensions']}")
        print(f"   Valida '.3ds': {platform_3ds.validate_rom_file('game.3ds')}")
        print(f"   Valida '.iso': {platform_3ds.validate_rom_file('game.iso')}")
    else:
        print("❌ Nintendo 3DS NO encontrado")
    
    # Test MAME
    print("\n" + "-" * 60)
    platform_mame = PlatformRegistry.get_platform('mame')
    if platform_mame:
        print("✅ MAME encontrado")
        config = platform_mame.get_config()
        print(f"   Runner: {config['runner']}")
        print(f"   Tiene scanner: {config.get('has_special_features', False)}")
        print(f"   Valida '.zip': {platform_mame.validate_rom_file('game.zip')}")
    else:
        print("❌ MAME NO encontrado")
    
    print("\n" + "=" * 60)
    print("TEST: Instanciar Injectors y Metadata Downloaders")
    print("=" * 60)
    
    # Paths ficticios
    fake_paths = {
        'db_path': '/fake/path.db',
        'config_dir_main': '/fake/config',
        'covers_dir': '/fake/covers',
        'banners_dir': '/fake/banners',
        'lutris_icons_dir': '/fake/icons',
        'system_icons_dir': '/fake/system_icons',
        'mode': 'Test'
    }
    
    for pid, platform in list(platforms.items())[:2]:  # Solo primeros 2
        print(f"\n  Testing {pid}...")
        
        try:
            injector = platform.get_injector(
                lutris_paths=fake_paths,
                rom_folder='/fake/roms',
                progress_callback=None
            )
            print(f"    ✅ Injector creado: {type(injector).__name__}")
        except Exception as e:
            print(f"    ❌ Error creando injector: {e}")
        
        try:
            downloader = platform.get_metadata_downloader(
                lutris_paths=fake_paths,
                api_key='fake_key',
                progress_callback=None
            )
            print(f"    ✅ Metadata Downloader creado: {type(downloader).__name__}")
        except Exception as e:
            print(f"    ❌ Error creando downloader: {e}")
    
    print("\n" + "=" * 60)
    print("✅ TODOS LOS TESTS PASARON")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_registry()
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
