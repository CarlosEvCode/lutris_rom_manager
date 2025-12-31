"""
Descargador de metadatos para Wii U
"""
from core.base_metadata import BaseMetadataDownloader

class WiiUMetadata(BaseMetadataDownloader):
    """Descargador específico para Wii U"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Correcciones manuales específicas de Wii U
        self.manual_fixes = {
            'The_Legend_of_Zelda_Breath_of_the_Wild': 'The Legend of Zelda Breath of the Wild',
            'Super_Mario_3D_World': 'Super Mario 3D World',
            'Mario_Kart_8': 'Mario Kart 8',
            'Splatoon': 'Splatoon',
            'Super_Smash_Bros_Wii_U': 'Super Smash Bros for Wii U'
        }
