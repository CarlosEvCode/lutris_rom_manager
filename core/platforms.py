"""
Configuración de plataformas soportadas
"""

PLATFORMS = {
    "3ds": {
        "name": "Nintendo 3DS",
        "runner": "citra",
        "extensions": [".cci", ".3ds", ".3dsx"],
        "default_extension": ".cci",
        "platform_name": "Nintendo 3DS",
        "default_folder": "~/Roms/3ds/",
        "disable_runtime": True,
        "has_special_features": False,
    },
    "ps1": {
        "name": "PlayStation 1",
        "runner": "duckstation",
        "extensions": [".chd", ".cue", ".bin", ".pbp", ".ecm"],
        "default_extension": ".chd",
        "platform_name": "Sony PlayStation",
        "default_folder": "~/Roms/ps1/",
        "disable_runtime": True,
        "has_special_features": False,
    },
    "ps2": {
        "name": "PlayStation 2",
        "runner": "pcsx2",
        "extensions": [".chd", ".iso", ".cso"],
        "default_extension": ".chd",
        "platform_name": "Sony PlayStation 2",
        "default_folder": "~/Roms/ps2/",
        "disable_runtime": False,  # PS2 usa runtime
        "has_special_features": False,
    },
    "mame": {
        "name": "MAME (Arcade)",
        "runner": "mame",
        "extensions": [".zip", ".7z"],
        "default_extension": ".zip",
        "platform_name": "Arcade",
        "default_folder": "~/Roms/mame/",
        "disable_runtime": True,  # MAME usa AppImage
        "has_special_features": True,
        "special_features": {
            "mame_scanner": {
                "enabled": False,
                "description": "Usar MAME AppImage para detectar nombres reales",
                "default_path": "/usr/games/mame",
                "requires_working_dir": True,
            }
        },
    },
    "wiiu": {
        "name": "Nintendo Wii U",
        "runner": "cemu",
        "extensions": [".wud", ".wux", ".rpx"],
        "default_extension": ".wud",
        "platform_name": "Nintendo Wii U",
        "default_folder": "~/Roms/wiiu/",
        "disable_runtime": True,
        "has_special_features": False,
    },
}


def get_platform_info(platform_key):
    """Obtiene la información de una plataforma"""
    return PLATFORMS.get(platform_key)


def get_all_platforms():
    """Retorna lista de todas las plataformas con sus keys"""
    return [(key, info["name"]) for key, info in PLATFORMS.items()]


def get_extensions_for_platform(platform_key):
    """Obtiene las extensiones soportadas para una plataforma"""
    platform = PLATFORMS.get(platform_key)
    return platform["extensions"] if platform else []
