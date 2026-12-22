"""Le figure prese dai simboli delle unità (le stesse delle vetrate degli anni)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from simboli import SIMBOLI
NOMI = {"labirinto": "1-1", "ciotola-oro": "2-3", "lucerna": "2-4", "pesce": "2-5", "catena": "3-1", "chiostro": "3-2", "candela-penna": "3-3", "cattedrale": "3-4", "campana": "3-5", "torchio": "4-1",
        "dono-scala": "4-2", "cannocchiale": "4-3", "bussola": "4-4", "fiore-pietra": "4-5", "atomo": "5-1", "finestra": "5-2", "chip": "5-3", "germoglio": "5-4", "tavola-rotonda": "1-5", "lente": "2-1", "libro-stella": "1-3"}
FIGURE = {k: (SIMBOLI[v][0], [x.replace('fill="c"', 'fill="t"').replace('stroke="c"', 'stroke="t"') for _, x in SIMBOLI[v][1]]) for k, v in NOMI.items()}
