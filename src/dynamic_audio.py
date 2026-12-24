import pygame
from pathlib import Path

class DynamicAudioManager:
    def __init__(self, audio_dir: Path):
        self.dir, self.vol, self.track = audio_dir, 0.35, None

    def set_volume(self, vol):
        self.vol = max(0.0, min(1.0, float(vol)))
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self.vol)

    def _pick_track(self, g):
        if g.mode in ('MENU', 'ACH') or (g.mode in ('BOOKS', 'OPT') and not g.state):
            return 'main_theme'
        if g.mode == 'INTRO':
            return 'intro_theme'
        if g.mode in ('END', 'BOOKS') or not g.state:
            return 'ending_theme'
        st, npc = g.state, getattr(g.v_dia, 'npc', '') or ''
        if (g.mode == 'DIA' and any(k in npc for k in ('Porfiry', 'Svidrigailov', 'Ilya'))) or st.stage in ('public_confession', 'porfiry_pact'):
            return 'confrontation_theme'
        if st.suspicion >= 70 or st.traits.get('paranoia', 0) >= 70:
            return 'tension_theme'
        return 'explore_night' if st.turn_idx >= 2 else 'explore_day'

    def sync(self, g):
        if not pygame.mixer.get_init():
            return
        nxt = self._pick_track(g)
        if nxt == self.track:
            return
        for ext in ('.ogg', '.mp3', '.wav'):
            p = self.dir / f'{nxt}{ext}'
            if p.exists() and p.stat().st_size > 2048:
                self.track = nxt
                pygame.mixer.music.fadeout(600)
                pygame.mixer.music.load(str(p))
                pygame.mixer.music.set_volume(self.vol)
                pygame.mixer.music.play(-1, fade_ms=600)
                return