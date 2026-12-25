from dynamic_audio import DynamicAudioManager
from portrait_cut import clean
import sys, pygame
from pathlib import Path
BASE = Path(sys._MEIPASS) if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent
ASSETS = BASE / 'assets'
class ResourceManager:
    def __init__(self):
        self.audio = DynamicAudioManager(ASSETS / Path(chr(97)+chr(117)+chr(100)+chr(105)+chr(111)))
        self.img_cache, self.sounds = {}, {}
        fp, fi = ASSETS / 'fonts' / 'EBGaramond.ttf', ASSETS / 'fonts' / 'EBGaramond-Italic.ttf'
        self.f_title = pygame.font.Font(str(fp), 30) if fp.exists() else pygame.font.SysFont('georgia', 28, bold=True)
        self.f_big = pygame.font.Font(str(fp), 46) if fp.exists() else pygame.font.SysFont('georgia', 44)
        self.f_text = pygame.font.Font(str(fp), 21) if fp.exists() else pygame.font.SysFont('georgia', 20)
        self.f_sub = pygame.font.Font(str(fp), 18) if fp.exists() else pygame.font.SysFont('georgia', 17)
        self.f_italic = pygame.font.Font(str(fi), 20) if fi.exists() else pygame.font.SysFont('georgia', 19, italic=True)
        self.f_ui = pygame.font.SysFont('segoeui', 15, bold=True)
        self.f_ui_sm = pygame.font.SysFont('segoeui', 13)
        for n in ['sfx_item', 'sfx_passos', 'sfx_pena', 'sfx_porta', 'sfx_relogio', 'sfx_coracao', 'sfx_sino']:
            p = ASSETS / 'audio' / f'{n}.wav'
            if p.exists(): self.sounds[n] = pygame.mixer.Sound(str(p))
        if 'sfx_pena' in self.sounds: self.sounds['sfx_pena'].set_volume(0.25)
    def path(self, rel): return ASSETS / 'images' / rel
    def play_sfx(self, n, vol=1.0):
        if n in self.sounds:
            ch = self.sounds[n].play()
            if ch: ch.set_volume(vol)
    def image(self, rel, size=None, keep_aspect=False):
        k = (rel, size, keep_aspect)
        if k in self.img_cache: return self.img_cache[k]
        p = ASSETS / 'images' / rel
        if not p.exists(): return None
        img = pygame.image.load(str(p)).convert_alpha()
        if rel.startswith('personagens/'): img = clean(img)
        if size:
            if keep_aspect:
                iw, ih = img.get_size(); sc = min(size[0]/iw, size[1]/ih)
                img = pygame.transform.smoothscale(img, (max(1, int(iw*sc)), max(1, int(ih*sc))))
            else: img = pygame.transform.smoothscale(img, size)
        self.img_cache[k] = img; return img