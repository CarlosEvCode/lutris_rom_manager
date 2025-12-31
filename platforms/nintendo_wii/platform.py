"""
Plataforma Nintendo Wii
"""
from ..base_platform import BasePlatform
from .injector import NintendoWiiInjector
from .metadata import NintendoWiiMetadata

class NintendoWiiPlatform(BasePlatform):
    """Implementación de Nintendo Wii con Dolphin"""
    
    def get_config(self) -> dict:
        """Configuración de Wii"""
        return {
            'runner': 'dolphin',
            'platform_name': 'Nintendo Wii',  # Importante para Lutris
            'extensions': ['.iso', '.wbfs', '.wad', '.ciso'],
            'has_special_features': False,
            'disable_runtime': False
        }
    
    def get_injector(self, lutris_paths: dict, rom_folder: str, progress_callback=None):
        """Retorna inyector de Wii"""
        return NintendoWiiInjector(
            lutris_paths=lutris_paths,
            platform_config=self.get_config(),
            rom_folder=rom_folder,
            progress_callback=progress_callback
        )
    
    def get_metadata_downloader(self, lutris_paths: dict, api_key: str, progress_callback=None):
        """Retorna descargador de metadatos de Wii"""
        return NintendoWiiMetadata(
            lutris_paths=lutris_paths,
            api_key=api_key,
            runner='dolphin',
            progress_callback=progress_callback
        )
    
    def validate_rom_file(self, filename: str) -> bool:
        """Valida extensión del archivo"""
        return any(filename.lower().endswith(ext) for ext in self.get_config()['extensions'])
    
    def get_display_info(self) -> dict:
        """Info para mostrar en GUI"""
        return {
            'name': 'Nintendo Wii',
            'runner': 'Dolphin',
            'icon': '🎮',
            'extensions': '.iso, .wbfs, .wad, .ciso'
        }
