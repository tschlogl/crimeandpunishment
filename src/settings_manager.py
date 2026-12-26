import sys, json, pygame
from pathlib import Path
CFG_FILE = (Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent) / 'saves' / 'settings.json'
def detect_win_res():
    sizes = pygame.display.get_desktop_sizes()
    dw, dh = sizes[0] if sizes else (1280, 720)
    if dw >= 1920 and dh >= 1080: return (1600, 900)
    return (1280, 720)
class SettingsManager:
    def __init__(self):
        self.reset(save_now=False)
        if CFG_FILE.exists():
            try: d = json.loads(CFG_FILE.read_text(encoding='utf-8'))
            except ValueError: d = {}
            self.music_vol, self.sfx_vol = d.get('music_vol',0.35), d.get('sfx_vol',0.70)
            self.display_mode = 'borderless' if d.get('display_mode') in ('borderless','full') else 'win'
            self.res_wh = tuple(d.get('res_wh', list(detect_win_res())))
            self.own_words, self.easy_games = d.get('own_words', True), d.get('easy_games', False); self.soft_fx, self.narrator = d.get('soft_fx', False), d.get('narrator', True); self.voices = d.get('voices', True); self.lang, self.text_speed, self.show_hints, self.show_tags = d.get('lang','en'), d.get('text_speed','norm'), d.get('show_hints',True), d.get('show_tags',True)
    def reset(self, save_now=True):
        self.music_vol, self.sfx_vol, self.display_mode, self.res_wh, self.lang, self.text_speed, self.show_hints, self.show_tags = 0.35, 0.70, 'borderless', detect_win_res(), 'en', 'norm', True, True
        self.soft_fx = False; self.narrator = self.voices = True; self.own_words = True; self.easy_games = False
        if save_now: self.save()
    def char_delay(self): return {'slow':48,'norm':24,'fast':0}.get(self.text_speed,24)
    def apply(self, res):
        res.audio.set_volume(self.music_vol)
        for k, s in res.sounds.items(): s.set_volume(self.sfx_vol * (0.5 if k.startswith('sfx_tecla') else 1.0))
    def save(self):
        CFG_FILE.parent.mkdir(exist_ok=True)
        CFG_FILE.write_text(json.dumps({'music_vol':round(self.music_vol,2),'sfx_vol':round(self.sfx_vol,2),'display_mode':self.display_mode,'res_wh':list(self.res_wh),'lang':self.lang,'text_speed':self.text_speed,'show_hints':self.show_hints,'show_tags':self.show_tags,'soft_fx':self.soft_fx,'narrator':self.narrator,'voices':self.voices,'own_words':self.own_words,'easy_games':self.easy_games},indent=2),encoding='utf-8')
