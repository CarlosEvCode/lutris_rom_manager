"""
Descargador de metadatos para Nintendo GameCube
"""
from core.base_metadata import BaseMetadataDownloader

class NintendoGameCubeMetadata(BaseMetadataDownloader):
    """Descargador específico para Nintendo GameCube"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Correcciones manuales específicas de GameCube
        self.manual_fixes = {
            'Super_Smash_Bros_Melee': 'Super Smash Bros Melee',
            'The_Legend_of_Zelda_The_Wind_Waker': 'The Legend of Zelda The Wind Waker',
            'The_Legend_of_Zelda_Twilight_Princess': 'The Legend of Zelda Twilight Princess',
            'Metroid_Prime': 'Metroid Prime',
            'Metroid_Prime_2_Echoes': 'Metroid Prime 2 Echoes',
            'Super_Mario_Sunshine': 'Super Mario Sunshine',
            'Mario_Kart_Double_Dash': 'Mario Kart Double Dash',
            'Resident_Evil_4': 'Resident Evil 4',
            'F_Zero_GX': 'F-Zero GX'
        }
