"""
Plataforma MAME
"""
from ..base_platform import BasePlatform
from .injector import MAMEInjector
from .metadata import MAMEMetadata
from .scanner import MAMEScanner

class MAMEPlatform(BasePlatform):
    """Implementación de MAME con scanner"""
    
    def get_config(self) -> dict:
        """Configuración de MAME"""
        return {
            'runner': 'mame',
            'platform_name': 'Arcade',
            'extensions': ['.zip', '.7z'],
            'has_special_features': True,
            'supports_recursive': False,
            'disable_runtime': False
        }
    
    def get_injector(self, lutris_paths: dict, rom_folder: str, progress_callback=None):
        """Retorna inyector de MAME"""
        return MAMEInjector(
            lutris_paths=lutris_paths,
            platform_config=self.get_config(),
            rom_folder=rom_folder,
            progress_callback=progress_callback
        )
    
    def get_metadata_downloader(self, lutris_paths: dict, api_key: str, progress_callback=None):
        """Retorna descargador de metadatos de MAME"""
        return MAMEMetadata(
            lutris_paths=lutris_paths,
            api_key=api_key,
            runner='mame',
            progress_callback=progress_callback
        )
    
    def get_scanner(self, mame_appimage_path: str):
        """Retorna scanner de MAME para obtener nombres reales"""
        return MAMEScanner(mame_appimage_path)
    
    def validate_rom_file(self, filename: str) -> bool:
        """Valida extensión del archivo"""
        return any(filename.lower().endswith(ext) for ext in self.get_config()['extensions'])
    
    def get_display_info(self) -> dict:
        """Info para mostrar en GUI"""
        return {
            'name': 'MAME',
            'runner': 'MAME',
            'icon': '🕹️',
            'extensions': '.zip, .7z'
        }
