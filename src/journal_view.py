from game_state import loc_label, npc_label
import re, pygame
from ornament import frame, cached
from mind import feeling, LABEL
from old_photo import photo
from ui_widgets import C_GOLD, Button, wrap_text
from profile_view import CloseSeal
from manuscript import get_epigraph, narrate_event, pt_name, PT_TURN, PT_FIX

INK, INK_RED = (38, 26, 18), (138, 34, 30)
EMO_MAP = {'pride':'raiva','rationalism':'neutro','empathy':'aliviado','guilt':'triste','paranoia':'desconfiado'}
TR_MAP = {'Morning':'Manhã','Afternoon':'Tarde','Evening':'Entardecer','Night':'Noite','Awoke feverish in the garret under the roof.':'Despertou febril na água-furtada sob o telhado.','Opened the door to Dmitri Razumikhin.':'Abriu a porta para Dmitri Razumikhin.','Kept the garret door locked in silence until Razumikhin left.':'Manteve a porta da água-furtada trancada em silêncio até Razumikhin partir.','Kept the door bolted in feverish silence.':'Manteve a porta trancada em silêncio febril.','Found the hidden axe under the sofa.':'Encontrou o machado escondido sob o sofá.'}

def loc_entry(s, pt):
    if not pt: return s
    s = re.sub(r'July (\d+), 1866', r'\1 de Julho de 1866', s)
    for k, v in PT_FIX.items(): s = s.replace(k, v)
    s = re.sub(r'Waited until (\w+)\.', lambda m: f'Aguardou até a chegada {PT_TURN.get(m.group(1), m.group(1))}.', s)
    for k, v in TR_MAP.items(): s = s.replace(k, v)
    s = re.sub(r'Arrived at (.+)\.', lambda m: f'Chegou: {pt_name(m.group(1))}.', s)
    s = re.sub(r'(?:^|(?<=: ))([^:]+) ended the conversation and left\.', lambda m: f'{npc_label(m.group(1), True)} encerrou a conversa.', s)
    s = re.sub(r'Spoke with (.+)\.', lambda m: f'Conversou com {npc_label(m.group(1), True)}.', s)
    return re.sub(r'Picked up (.+)\.', lambda m: f'Recolheu: {pt_name(m.group(1))}.', s)

class JournalView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.btn_mode, self.btn_export, self.scroll, self.book_mode = res, i18n, None, None, None, 0, False
    def draw(self, surf, state, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,225)); surf.blit(s, (0,0))
        bx, by, bw, bh = 74, 72, 1132, 620; bg = self._book(bw, bh); surf.blit(bg, (bx, by)); frame(surf, (bx, by, bw, bh)); row = lambda i: by + 78 + int(i * 23.36)
        def put(font, txt, x, i, col): s = font.render(txt, True, col); surf.blit(s, (x, row(i) - font.get_ascent() + 1)); return s.get_width()
        lx, rx, pw_pg = bx + 213, bx + 607, 316
        pt = (state.lang == 'pt'); hdr = ('MANUSCRITO' if pt else 'MANUSCRIPT') if self.book_mode else ('CRÔNICA DE RASKÓLNIKOV' if pt else 'CHRONICLE OF RASKOLNIKOV')
        put(self.res.f_text, hdr, lx, 0, INK); put(self.res.f_sub, loc_entry(f'{"Dia" if pt else "Day"} {state.day} - {state.date_str()}', pt), lx, 1, INK_RED)
        traits = getattr(state, 'traits', {'rationalism':50}); dom = max(traits, key=traits.get)
        art = photo(self.res, f'personagens/raskolnikov/raskolnikov_sem_chapeu_{EMO_MAP.get(dom,"neutro")}.png', (150, 204), 3.0, clip=True)
        if art: surf.blit(art, art.get_rect(center=(lx + 74, row(6) + 16)))
        meta = [self.i18n.t(f'prof.arch_{dom}'), loc_label(state.location, pt), LABEL[feeling(state)][0 if pt else 1], f'{self.i18n.t("jrn.folio")}: {len(getattr(state,"chronicle",state.journal))}']; im = 3
        for i, txt in enumerate(meta):
            for l in wrap_text(txt, self.res.f_sub, pw_pg - 172)[:2]: put(self.res.f_sub, l, lx + 172, im, INK if i else INK_RED); im += 1
        for i, ql in enumerate(wrap_text(self.i18n.t(f'jrn.quote_{dom}'), self.res.f_italic, pw_pg)[:5]): put(self.res.f_italic, ql, lx, 13 + i, (78, 56, 38))
        m_lbl = ('DIÁRIO' if pt else 'DIARY') if self.book_mode else ('MANUSCRITO' if pt else 'MANUSCRIPT')
        self.btn_mode = Button((rx, by + 38, 150, 30), m_lbl, self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_export = Button((rx + 160, by + 38, 132, 30), 'EXPORTAR' if pt else 'EXPORT', self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_close = CloseSeal((bx + bw - 68, by + 24, 36, 36), self.res.f_sub, INK_RED, (242, 226, 198))
        self.btn_mode.draw(surf, mpos); self.btn_export.draw(surf, mpos); self.btn_close.draw(surf, mpos)
        lines = []
        if self.book_mode:
            cur_d = None
            for it in getattr(state, 'chronicle', []):
                if it.get('day') != cur_d:
                    cur_d = it.get('day', 1); lines.append((True, f'--- {"Capítulo" if pt else "Chapter"} {cur_d} ---'))
                    for l in wrap_text(f'"{get_epigraph(cur_d, state.lang)}"', self.res.f_italic, pw_pg): lines.append((False, l))
                who, tx = it.get('who', ''), (narrate_event(it.get('txt', ''), pt) if it.get('who') == 'NARRATOR' else it.get('txt', '')); pref = '' if who == 'NARRATOR' else f'{npc_label(who, pt)}: - '
                for i_l, l in enumerate(wrap_text(pref + tx, self.res.f_italic, pw_pg)): lines.append((i_l == 0 and who != 'NARRATOR', l))
        else:
            for entry in reversed(state.journal):
                for i_l, l in enumerate(wrap_text(loc_entry(entry.replace(chr(8226), '-'), pt), self.res.f_italic, pw_pg)): lines.append((i_l == 0, l))
                lines.append((False, ''))
        n = 18; max_sc = max(0, len(lines) - n); self.scroll = max(0, min(self.scroll, max_sc))
        for i, (is_hdr, l) in enumerate(lines[self.scroll:self.scroll + n]): put(self.res.f_italic, l, rx, i + 1, INK_RED if is_hdr else INK) if l else None
        put(self.res.f_italic, f'{-(-self.scroll // n) + 1}/{max(1, -(-len(lines) // n))}', rx + pw_pg - 40, 20, (115, 92, 68))

    def _book(self, w, h, z=1.28):
        """O livro aproximado: as linhas pautadas da pintura ficam na altura exata das linhas de texto."""
        def make():
            img = pygame.transform.smoothscale(pygame.image.load(str(self.res.path('ui/bg_livro_aberto.png'))).convert(), (int(w * z), int(h * z))); return img.subsurface(((img.get_width() - w) // 2, (img.get_height() - h) // 2, w, h)).copy()
        return cached(('book', w, h), make)
