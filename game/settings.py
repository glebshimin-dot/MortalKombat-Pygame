from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'src' / 'assets'
WIDTH, HEIGHT, FPS = 1000, 600, 60
GRAVITY = 2
GROUND = HEIGHT - 110
IDLE_FRAME_DURATION_MS = 250
AUDIO_ENABLED = True
MUSIC_VOLUME = 0.5
EFFECTS_VOLUME = 0.5
FRAME_MS = {'idle': IDLE_FRAME_DURATION_MS, 'walk': 100, 'jump': 100, 'attack1': 100, 'attack2': 100, 'hurt': 100, 'death': 100}
