import pygame
from pathlib import Path

INDOOR = ('Garret', 'Sonya', 'Katerina', 'Pulcheria', 'Lodging', 'Porfiry', 'Pawnbroker', 'Stairwell', 'Police')


class DynamicAudioManager:
    """Trilha por cena, com troca suave que nao trava o jogo, e uma camada de som ambiente por baixo."""
    def __init__(self, audio_dir: Path):
        self.dir, self.vol, self.track, self.pending = audio_dir, 0.35, None, None; self.amb, self.amb_key, self.amb_t = {}, None, (0.0, 0.0)
        pygame.mixer.set_num_channels(16); pygame.mixer.set_reserved(2); self.chs = [pygame.mixer.Channel(0), pygame.mixer.Channel(1)]

    def set_volume(self, vol):
        self.vol = max(0.0, min(1.0, float(vol)))
        if pygame.mixer.get_init(): pygame.mixer.music.set_volume(self.vol)

    def _pick_track(self, g):
        mode = g.confirm[3] if g.mode == 'CONFIRM' else g.mode
        if not g.state: return 'main_theme'
        if mode == 'INTRO': return 'intro_theme'
        if mode in ('END', 'BOOKS'): return 'ending_theme'
        st, npc = g.state, getattr(g.v_dia, 'npc', '') or ''
        if mode in ('DIA', 'INV') and (mode == 'DIA' or g.v_inv.npc_mode) and any(k in npc for k in ('Porfiry', 'Svidrigailov', 'Ilya')): return 'confrontation_theme'
        if st.suspicion >= 70 or st.traits.get('paranoia', 0) >= 80: return 'tension_theme'
        return 'explore_night' if st.turn_idx >= 2 else 'explore_day'

    def _file(self, name):
        for ext in ('.ogg', '.mp3', '.wav'):
            p = self.dir / f'{name}{ext}'
            if p.exists() and p.stat().st_size > 2048: return p
        return None

    def _ambience(self, g):
        """(rua, chuva), de 0 a 1."""
        if not g.state: return (0.35, 0.30)
        if g.mode in ('INTRO', 'END', 'DAWN'): return (0.25, 0.0)
        ind = any(k in g.state.location for k in INDOOR); rain = 1.0 if g.state.turn_idx == 2 else 0.0
        street = (0.18 if ind else 0.8) * (0.5 if g.state.turn_idx == 3 else 1.0); return (street, rain * (0.22 if ind else 0.6))

    def sync(self, g):
        if not pygame.mixer.get_init(): return
        now = pygame.time.get_ticks(); nxt = self._pick_track(g)
        if self.pending:
            self.pending = (nxt, self.pending[1])
            if now - self.pending[1] >= 650:
                p = self._file(self.pending[0]); self.track, self.pending = self.pending[0], None
                if p: pygame.mixer.music.load(str(p)); pygame.mixer.music.set_volume(self.vol); pygame.mixer.music.play(-1, fade_ms=900)
            elif now < self.pending[1] + 650: pygame.mixer.music.set_volume(self.vol * max(0.0, 1 - (now - self.pending[1]) / 600.0))
        elif nxt != self.track: self.pending = (nxt, now if self.track else now - 700)
        tgt = self._ambience(g); self.amb_t = tuple(a + (b - a) * 0.03 for a, b in zip(self.amb_t, tgt))
        for i, name in enumerate(('st_petersburg_ambience', 'amb_chuva')):
            if name not in self.amb:
                p = self.dir / f'{name}.wav'; self.amb[name] = pygame.mixer.Sound(str(p)) if p.exists() else None
                if self.amb[name]: self.chs[i].play(self.amb[name], -1)
            self.chs[i].set_volume(self.amb_t[i] * min(1.0, self.vol * 1.6))
