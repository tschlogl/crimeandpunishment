from game_state import loc_label, npc_label
import re, pygame
from ui_widgets import C_GOLD, Button, wrap_text, draw_panel
from profile_view import CloseSeal
from manuscript import get_epigraph, narrate_event, pt_name, PT_TURN, PT_FIX

INK, INK_RED, PAGE = (38, 26, 18), (138, 34, 30), (232, 220, 194)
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
        bx, by, bw, bh = 74, 68, w - 148, h - 100; bg = self.res.image('ui/bg_livro_aberto.png', (bw, bh))
        if bg: surf.blit(bg, (bx, by)); pygame.draw.rect(surf, C_GOLD, (bx, by, bw, bh), 1, border_radius=12)
        else: draw_panel(surf, (bx, by, bw, bh), (48, 28, 20, 255)); pygame.draw.rect(surf, PAGE, (bx+18, by+16, bw-36, bh-32), border_radius=8)
        lx, rx, pw_pg, py, ph = (bx + 236, bx + 622, 236, by + 94, bh - 160) if bg else (bx + 46, bx + bw // 2 + 28, (bw - 36) // 2 - 58, by + 34, bh - 64)
        pt = (state.lang == 'pt'); hdr = ('MANUSCRITO' if pt else 'MANUSCRIPT') if self.book_mode else ('CRÔNICA DE RASKOLNIKOV' if pt else 'CHRONICLE OF RASKOLNIKOV')
        surf.blit(self.res.f_sub.render(hdr, True, INK), (lx, py))
        dt_txt = loc_entry(f'{"Dia" if pt else "Day"} {state.day} - {state.date_str()}', pt)
        surf.blit(self.res.f_sub.render(dt_txt, True, INK_RED), (lx, py + 30))
        traits = getattr(state, 'traits', {'rationalism':50}); dom = max(traits, key=traits.get)
        fr = pygame.Rect(lx, py + 64, 118, 166); pygame.draw.rect(surf, (152, 124, 88), fr, 1, border_radius=4)
        art = self.res.image(f'personagens/raskolnikov/raskolnikov_sem_chapeu_{EMO_MAP.get(dom,"neutro")}.png', (116, 164), True)
        if art: surf.blit(art, art.get_rect(midbottom=(fr.centerx, fr.bottom - 1)))
        meta = [self.i18n.t(f'prof.arch_{dom}'), loc_label(state.location, pt), f'{self.i18n.t("jrn.folio")}: {len(getattr(state,"chronicle",state.journal))}']
        ym = py + 66
        for i, txt in enumerate(meta):
            for l in wrap_text(txt, self.res.f_sub, pw_pg - 126)[:3]:
                surf.blit(self.res.f_sub.render(l, True, INK if i else INK_RED), (lx + 126, ym)); ym += 21
            ym += 12
        yq = py + 276
        for ql in wrap_text(self.i18n.t(f'jrn.quote_{dom}'), self.res.f_italic, pw_pg)[:4]:
            surf.blit(self.res.f_italic.render(ql, True, (78, 56, 38)), (lx, yq)); yq += 24
        m_lbl = ('DIÁRIO' if pt else 'DIARY') if self.book_mode else ('MANUSCRITO' if pt else 'MANUSCRIPT')
        self.btn_mode = Button((rx, py - 4, 140, 30), m_lbl, self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_export = Button((rx + 148, py - 4, 124, 30), 'EXPORTAR' if pt else 'EXPORT', self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_close = CloseSeal((bx + bw - 54, by + 16, 36, 36), self.res.f_sub, INK_RED, (242, 226, 198))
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
        max_sc = max(0, len(lines) - 13); self.scroll = max(0, min(self.scroll, max_sc)); yf = py + 40
        for is_hdr, l in lines[self.scroll : self.scroll + 13]:
            if l: surf.blit(self.res.f_italic.render(l, True, INK_RED if is_hdr else INK), (rx, yf))
            yf += 27
        pg = self.res.f_italic.render(f'{self.scroll // 13 + 1}/{max(1, (len(lines) + 12) // 13)}', True, (115, 92, 68))
        surf.blit(pg, (rx + pw_pg - pg.get_width(), py + ph - 12))