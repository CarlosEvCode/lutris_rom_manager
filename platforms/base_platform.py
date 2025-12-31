"""
Clase base abstracta para plataformas
Todas las plataformas heredan de aquí
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional

class BasePlatform(ABC):
    """Clase abstracta base para todas las plataformas"""
    
    @abstractmethod
    def get_config(self) -> Dict:
        """
        Retorna la configuración de la plataforma
        Debe incluir: runner, platform_name, extensions, has_special_features, disable_runtime
        """
        pass
    
    @abstractmethod
    def get_injector(self, lutris_paths: Dict, rom_folder: str, progress_callback=None):
        """Retorna el inyector específico de la plataforma"""
        pass
    
    @abstractmethod
    def get_metadata_downloader(self, lutris_paths: Dict, api_key: str, progress_callback=None):
        """Retorna el descargador de metadatos específico de la plataforma"""
        pass
    
    @abstractmethod
    def validate_rom_file(self, filename: str) -> bool:
        """Valida si el archivo es una ROM válida para esta plataforma"""
        pass
    
    @abstractmethod
    def get_display_info(self) -> Dict:
        """Información para mostrar en la interfaz"""
        pass

