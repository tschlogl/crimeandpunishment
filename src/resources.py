from dynamic_audio import DynamicAudioManager
from portrait_cut import clean
import random, sys, pygame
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
        self.f_read, self.f_read_i, self.f_press, self.f_head = [pygame.font.Font(str(f), n) if f.exists() else pygame.font.SysFont('georgia', n - 1) for f, n in ((fp, 20), (fi, 20), (fp, 16), (fp, 24))]
        self.f_ui = pygame.font.Font(str(fp), 19) if fp.exists() else pygame.font.SysFont('georgia', 16)
        self.f_ui_sm = pygame.font.Font(str(fp), 16) if fp.exists() else pygame.font.SysFont('georgia', 14)
        for p in (ASSETS / 'audio').glob('sfx_*.wav'): self.sounds[p.stem] = pygame.mixer.Sound(str(p))
        self.keys, self.key_last, self.key_gap, self.key_t = [n for n in self.sounds if n.startswith('sfx_tecla')], '', 90, 0
    def path(self, rel): return ASSETS / 'images' / rel
    def play_sfx(self, n, vol=1.0):
        if n in self.sounds:
            ch = self.sounds[n].play()
            if ch: ch.set_volume(vol)
    def type_key(self, vol=1.0):
        """Uma batida da maquina de escrever: nunca a mesma tecla duas vezes seguidas, com ritmo e forca irregulares."""
        now = pygame.time.get_ticks()
        if now - self.key_t < self.key_gap or not self.keys: return
        self.key_t, self.key_gap = now, random.randint(78, 150); self.key_last = random.choice([k for k in self.keys if k != self.key_last]); self.play_sfx(self.key_last, vol * random.uniform(0.6, 1.0))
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