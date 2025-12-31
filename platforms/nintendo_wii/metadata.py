"""
Descargador de metadatos para Nintendo Wii
"""
from core.base_metadata import BaseMetadataDownloader

class NintendoWiiMetadata(BaseMetadataDownloader):
    """Descargador específico para Nintendo Wii"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Correcciones manuales específicas de Wii
        self.manual_fixes = {
            'Super_Mario_Galaxy': 'Super Mario Galaxy',
            'Super_Mario_Galaxy_2': 'Super Mario Galaxy 2',
            'The_Legend_of_Zelda_Twilight_Princess': 'The Legend of Zelda Twilight Princess',
            'The_Legend_of_Zelda_Skyward_Sword': 'The Legend of Zelda Skyward Sword',
            'Super_Smash_Bros_Brawl': 'Super Smash Bros Brawl',
            'Mario_Kart_Wii': 'Mario Kart Wii',
            'Wii_Sports': 'Wii Sports',
            'New_Super_Mario_Bros_Wii': 'New Super Mario Bros Wii'
        }
