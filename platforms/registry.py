"""
Registro centralizado de plataformas
Carga dinámicamente todas las plataformas disponibles
"""
from typing import Dict, Optional
from .base_platform import BasePlatform

class PlatformRegistry:
    """Registro dinámico de todas las plataformas"""
    
    _platforms: Dict[str, BasePlatform] = {}
    _initialized = False
    
    @classmethod
    def initialize(cls):
        """Inicializa y registra todas las plataformas disponibles"""
        if cls._initialized:
            return
        
        # Importar y registrar cada plataforma
        from .nintendo_3ds import Nintendo3DSPlatform
        from .playstation_1 import PlayStation1Platform
        from .playstation_2 import PlayStation2Platform
        from .mame import MAMEPlatform
        from .wii_u import WiiUPlatform
        from .nintendo_wii import NintendoWiiPlatform
        from .nintendo_gamecube import NintendoGameCubePlatform
        
        cls._register_platform('nintendo_3ds', Nintendo3DSPlatform())
        cls._register_platform('playstation_1', PlayStation1Platform())
        cls._register_platform('playstation_2', PlayStation2Platform())
        cls._register_platform('mame', MAMEPlatform())
        cls._register_platform('wii_u', WiiUPlatform())
        cls._register_platform('nintendo_wii', NintendoWiiPlatform())
        cls._register_platform('nintendo_gamecube', NintendoGameCubePlatform())
        
        cls._initialized = True
    
    @classmethod
    def _register_platform(cls, platform_id: str, platform: BasePlatform):
        """Registra una plataforma"""
        cls._platforms[platform_id] = platform
    
    @classmethod
    def get_platform(cls, platform_id: str) -> Optional[BasePlatform]:
        """Obtiene una plataforma por su ID"""
        if not cls._initialized:
            cls.initialize()
        return cls._platforms.get(platform_id)
    
    @classmethod
    def get_all_platforms(cls) -> Dict[str, BasePlatform]:
        """Retorna todas las plataformas registradas"""
        if not cls._initialized:
            cls.initialize()
        return cls._platforms.copy()
    
    @classmethod
    def get_platform_ids(cls) -> list:
        """Retorna lista de IDs de plataformas"""
        if not cls._initialized:
            cls.initialize()
        return list(cls._platforms.keys())
    
    @classmethod
    def get_platform_names(cls) -> Dict[str, str]:
        """Retorna diccionario de ID -> Nombre"""
        if not cls._initialized:
            cls.initialize()
        return {
            pid: platform.get_display_info()['name']
            for pid, platform in cls._platforms.items()
        }
