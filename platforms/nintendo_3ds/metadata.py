"""
Descargador de metadatos para Nintendo 3DS
"""
from core.base_metadata import BaseMetadataDownloader

class Nintendo3DSMetadata(BaseMetadataDownloader):
    """Descargador específico para Nintendo 3DS"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Correcciones manuales específicas de 3DS
        self.manual_fixes = {
            'Pokemon_Omega_Ruby': 'Pokemon Omega Ruby',
            'Pokemon_Alpha_Sapphire': 'Pokemon Alpha Sapphire',
            'Animal_Crossing_New_Leaf': 'Animal Crossing New Leaf',
            'Mario_Kart_7': 'Mario Kart 7',
            'Super_Smash_Bros': 'Super Smash Bros for Nintendo 3DS'
        }
