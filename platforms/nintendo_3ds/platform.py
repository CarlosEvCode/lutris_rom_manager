"""
Plataforma Nintendo 3DS
"""
from ..base_platform import BasePlatform
from .injector import Nintendo3DSInjector
from .metadata import Nintendo3DSMetadata

class Nintendo3DSPlatform(BasePlatform):
    """Implementación de Nintendo 3DS"""
    
    def get_config(self) -> dict:
        """Configuración de Nintendo 3DS"""
        return {
            'runner': 'citra',
            'platform_name': 'Nintendo 3DS',
            'extensions': ['.cci', '.3ds', '.3dsx'],
            'has_special_features': False,
            'disable_runtime': True
        }
    
    def get_injector(self, lutris_paths: dict, rom_folder: str, progress_callback=None):
        """Retorna inyector de 3DS"""
        return Nintendo3DSInjector(
            lutris_paths=lutris_paths,
            platform_config=self.get_config(),
            rom_folder=rom_folder,
            progress_callback=progress_callback
        )
    
    def get_metadata_downloader(self, lutris_paths: dict, api_key: str, progress_callback=None):
        """Retorna descargador de metadatos de 3DS"""
        return Nintendo3DSMetadata(
            lutris_paths=lutris_paths,
            api_key=api_key,
            runner='citra',
            progress_callback=progress_callback
        )
    
    def validate_rom_file(self, filename: str) -> bool:
        """Valida extensión del archivo"""
        return any(filename.lower().endswith(ext) for ext in self.get_config()['extensions'])
    
    def get_display_info(self) -> dict:
        """Info para mostrar en GUI"""
        return {
            'name': 'Nintendo 3DS',
            'runner': 'Citra',
            'icon': '🎮',
            'extensions': '.cci, .3ds, .3dsx'
        }
