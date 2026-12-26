import json, pygame
from pathlib import Path
from mind import feeling, level

INDOOR = ('Garret', 'Sonya', 'Katerina', 'Pulcheria', 'Lodging', 'Porfiry', 'Pawnbroker', 'Stairwell', 'Police', 'Kitchen')
PLACES = (('Sonya', 'sonia'), ('Katerina', 'familia'), ('Pulcheria', 'familia'), ('Pawnbroker', 'usuraria'), ('Building', 'usuraria'), ('Haymarket', 'praca'), ('Bridge', 'praca'), ('Lodging', 'svidrigailov'), ('Garden', 'sonia'))
LAYERS = ('st_petersburg_ambience', 'amb_chuva', 'amb_vento', 'amb_zumbido', 'amb_multidao')


def crowd(st):
    """Vozerio: cheio na praca e na taberna, quase nada de madrugada na praca, zero nos outros lugares."""
    k = next((v for n, v in (('Haymarket', (0.6, 0.75, 0.5, 0.12)), ('Tavern', (0.2, 0.32, 0.42, 0.5))) if n in st.location), None); return k[st.turn_idx] if k else 0.0


class DynamicAudioManager:
    """Trilha por cena (data/music.json), com troca suave, rodizio de faixas e camadas de som ambiente por baixo."""
    def __init__(self, audio_dir: Path):
        self.dir, self.vol, self.track, self.pending = audio_dir, 0.35, None, None; self.amb, self.amb_t = {}, (0.0,) * len(LAYERS); self.pos, self.name, self.t0 = {}, None, 0
        self.lists = json.loads((audio_dir.parent.parent / 'data' / 'music.json').read_text(encoding='utf-8')); self.gain = self.lists.pop('gain')
        pygame.mixer.set_num_channels(24); pygame.mixer.set_reserved(len(LAYERS) + 1); self.voice, self.duck = pygame.mixer.Channel(len(LAYERS)), 1.0; self.chs = [pygame.mixer.Channel(i) for i in range(len(LAYERS))]

    def set_volume(self, vol):
        self.vol = max(0.0, min(1.0, float(vol)))
        if pygame.mixer.get_init(): pygame.mixer.music.set_volume(self._v())
    def _v(self): return self.vol * self.gain.get(self.name, 1.0) * self.duck

    def say(self, name, vol):
        """Toca uma fala (narrador em narr/, personagens em voz/) e devolve quantos milissegundos ela dura (0 se nao houver som). A musica abaixa enquanto ele fala."""
        p = self.dir / f"{name if '/' in name else 'narr/' + name}.ogg"
        if not pygame.mixer.get_init() or not p.exists() or vol <= 0: return 0
        s = pygame.mixer.Sound(str(p)); self.voice.play(s); self.voice.set_volume(min(1.0, vol * 1.4)); return int(s.get_length() * 1000)
    def hush(self, ms): self.voice.fadeout(ms) if pygame.mixer.get_init() and self.voice.get_busy() else None

    def _pick_track(self, g):
        mode = g.confirm[3] if g.mode == 'CONFIRM' else g.mode
        if not g.state: return 'main_theme'
        if mode == 'INTRO': return 'intro_theme'
        if mode == 'DAWN' and g.v_journey.on() and g.v_journey.key in ('1', 'siberia'): return 'intro_theme' if g.v_journey.key == '1' else 'ending_theme'
        if mode == 'NIGHT': return 'night'
        if mode in ('END', 'BOOKS'): return 'ending_theme'
        st, npc = g.state, getattr(g.v_dia, 'npc', '') or ''
        if mode in ('DIA', 'INV') and (mode == 'DIA' or g.v_inv.npc_mode):
            if 'Svidrigailov' in npc: return 'svidrigailov'
            if any(k in npc for k in ('Porfiry', 'Ilya')): return 'confrontation_theme'
        if st.suspicion >= 70 or st.traits.get('paranoia', 0) >= 80 or st.dread >= 78: return 'tension_theme'
        return next((v for k, v in PLACES if k in st.location), 'explore_night' if st.turn_idx >= 2 else 'explore_day')

    def _file(self, name):
        p = self.dir / f'{name}.ogg'; return p if p.exists() else None

    def _start(self, fade):
        """Toca a proxima faixa da lista da situacao; ao voltar a um lugar, a lista continua de onde parou."""
        ls = [n for n in self.lists.get(self.track, [self.track]) if self._file(n)]
        if not ls: return
        i = self.pos.get(self.track, 0) % len(ls); self.pos[self.track] = i + 1; self.name, self.t0 = ls[i], pygame.time.get_ticks()
        try: pygame.mixer.music.load(str(self._file(self.name))); pygame.mixer.music.set_volume(self._v()); pygame.mixer.music.play(fade_ms=fade)
        except pygame.error: return

    def _ambience(self, g):
        """(rua, chuva, vento, zumbido, multidao), de 0 a 1."""
        if not g.state: return (0.35, 0.30, 0.15, 0.0, 0.0)
        if g.mode == 'NIGHT': e = g.v_night.n['emo'] if g.v_night.n else 'medo'; return (0.05, 0.0, 0.55 if e in ('medo', 'vertigem') else 0.2, 0.75 if e in ('panico', 'paranoia') else 0.3, 0.0)
        if g.mode in ('INTRO', 'END', 'DAWN'): return (0.25, 0.0, 0.2, 0.0, 0.0)
        st = g.state; ind = any(k in st.location for k in INDOOR); rain = 1.0 if st.turn_idx == 2 else 0.0; hum = level(st) * (0.55 if feeling(st) in ('panico', 'vertigem') else 0.25)
        return ((0.18 if ind else 0.8) * (0.5 if st.turn_idx == 3 else 1.0), rain * (0.22 if ind else 0.6), (0.5 if 'Bridge' in st.location else 0.15 if ind else 0.25) * (1.3 if st.turn_idx == 3 else 0.7), hum, crowd(st))

    def sync(self, g):
        if not pygame.mixer.get_init(): return
        now = pygame.time.get_ticks(); nxt = self._pick_track(g); goal = 0.38 if self.voice.get_busy() else 1.0
        if abs(goal - self.duck) > 0.01: self.duck += (goal - self.duck) * 0.06; pygame.mixer.music.set_volume(self._v())
        if self.pending:
            self.pending = (nxt, self.pending[1])
            if now - self.pending[1] >= 650: self.track, self.pending = self.pending[0], None; self._start(900)
            else: pygame.mixer.music.set_volume(self._v() * max(0.0, 1 - (now - self.pending[1]) / 600.0))
        elif nxt != self.track: self.pending = (nxt, now if self.track else now - 700)
        elif now - self.t0 > 4000 and not pygame.mixer.music.get_busy(): self._start(1500)
        tgt = self._ambience(g); self.amb_t = tuple(a + (b - a) * 0.03 for a, b in zip(self.amb_t, tgt))
        for i, name in enumerate(LAYERS):
            if name not in self.amb:
                p = self.dir / f'{name}.wav'; self.amb[name] = pygame.mixer.Sound(str(p)) if p.exists() else None
                if self.amb[name]: self.chs[i].play(self.amb[name], -1)
            self.chs[i].set_volume(self.amb_t[i] * min(1.0, self.vol * 1.6))
