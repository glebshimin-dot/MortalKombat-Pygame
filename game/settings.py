from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'src' / 'assets'
WIDTH, HEIGHT, FPS = 1000, 600, 60
GRAVITY = 2
GROUND = HEIGHT - 110
FRAME_MS = {'idle': 250, 'walk': 100, 'jump': 100, 'attack1': 100, 'attack2': 100, 'hurt': 100, 'death': 100}
