import queue, sys, pygame, win_sound, story, book
from i18n import I18n
from resources import ResourceManager, ASSETS
from exploration_view import ExplorationView
from dialogue_view import DialogueView
from inventory_view import InventoryView
from menu_view import MenuView
from modal_view import ModalView
from intro_view import IntroView
from options_view import OptionsView
from profile_view import ProfileView
from journal_view import JournalView
from books_view import BooksView
from achievements_view import AchievementsView
from map_view import MapView
from search_view import SearchView
from story_view import StoryView
from journey_view import JourneyView
from scene_view import SceneView
from press_view import PressView
from slots_view import SlotsView
from night_view import NightView
from mind_fx import MindFX
from settings_manager import SettingsManager
from telemetry import install_crash_hook
from game_actions import W, H, apply_display, map_pos, trigger_ending, new_day, refresh_env, night_then
from save_system import save_game
from event_handlers import handle_event
from game_renderer import render_frame

class Game:
    def __init__(self):
        install_crash_hook(); pygame.init(); self._mixer(); pygame.key.set_repeat(400, 40)
        self._icon(); self.cfg = SettingsManager(); self.win_surf = apply_display(self.cfg)
        self.screen = pygame.Surface((W, H)); pygame.display.set_caption('Crime and Punishment')
        self.win_surf.fill((20, 18, 16)); pygame.display.flip(); pygame.event.pump()
        win_sound.start(); self.clock = pygame.time.Clock(); self.i18n = I18n(self.cfg.lang)
        self.res = ResourceManager()
        self.cfg.apply(self.res); self.state = None
        self.v_exp = ExplorationView(self.res, self.i18n); self.v_dia = DialogueView(self.res, self.i18n)
        self.v_inv = InventoryView(self.res, self.i18n); self.v_menu = MenuView(self.res, self.i18n)
        self.v_mod = ModalView(self.res, self.i18n); self.v_intro = IntroView(self.res, self.i18n)
        self.v_opt = OptionsView(self.res, self.i18n); self.v_prof = ProfileView(self.res, self.i18n)
        self.v_jrn = JournalView(self.res, self.i18n); self.v_books = BooksView(self.res, self.i18n); self.v_ach = AchievementsView(self.res, self.i18n)
        self.v_map = MapView(self.res, self.i18n); self.v_slots = SlotsView(self.res, self.i18n); self.v_srch = SearchView(self.res, self.i18n); self.v_story, self.v_journey = StoryView(self.res, self.i18n), JourneyView(self.res, self.i18n); self.v_scene, self.v_press = SceneView(self.res, self.i18n), PressView(self.res, self.i18n); self.v_night, self.mind = NightView(self.res, self.i18n), MindFX(self.res)
        self.inbox, self.dia_token, self.lm_warned, self.confirm, self.toast_queue = queue.Queue(), 0, False, None, []
        self.opt_return = self.sub_return = self.books_return = 'MENU'
        self.mode, self.toast, self.toast_until = 'MENU', '', 0
        self.fade_ts, self.fade_next, self.fade_cost, self.last_book = 0, None, 0, None
    def _icon(self):
        """Icone da janela e da barra de tarefas (sem isso o Windows mostra o icone do Python)."""
        if sys.platform == 'win32': __import__('ctypes').windll.shell32.SetCurrentProcessExplicitAppUserModelID('CrimeAndPunishment.Game')
        p = ASSETS / 'images' / 'ui' / 'icone.png'
        if p.exists(): pygame.display.set_icon(pygame.image.load(str(p)))
    def _mixer(self):
        try: pygame.mixer.init()
        except pygame.error: pygame.mixer.quit(); __import__('os').environ['SDL_AUDIODRIVER'] = 'dummy'; pygame.mixer.init()
    def notify(self, msg):
        if msg and msg != self.toast and msg not in self.toast_queue: self.toast_queue = (self.toast_queue + [msg])[-4:]
    def finish(self, end): trigger_ending(self, end)
    def ask(self, title, text, yes, fn): self.confirm, self.confirm_fn, self.mode = (title, text, yes, self.mode), fn, 'CONFIRM'
    def ask_end(self, end):
        pt = self.i18n.lang == 'pt'; pact = end == 'porfiry_pact'
        title = ('Selar o pacto?' if pact else 'Confessar o crime?') if pt else ('Seal the pact?' if pact else 'Confess the crime?')
        text = ('Porfíri arquivará o caso e ninguém jamais saberá. Só você. Esta escolha encerra a história.' if pact else 'Diante de todos, você dirá o que fez. Não haverá volta. Esta escolha encerra a história.') if pt else ('Porfiry will close the case and no one will ever know. Only you. This choice ends the story.' if pact else 'Before everyone, you will say what you did. There is no way back. This choice ends the story.')
        self.ask(title, text, 'SIM' if pt else 'YES', lambda: trigger_ending(self, end) if pact else book.confess(self))
    def travel(self, dest, cost): self.res.play_sfx('sfx_passos'); self.fade_ts, self.fade_next, self.fade_cost, self.mode = pygame.time.get_ticks(), dest, cost, 'EXP'
    def arrive(self):
        s, dest, cost, day = self.state, self.fade_next, self.fade_cost, self.state.day; self.fade_next = None; turned = s.advance(cost)
        story.on_time(self, day)
        s.location = dest; s.known_locs.add(dest); s.add_log(f'Arrived at {dest}.'); story.on_visit(self)
        if turned: self.fade_ts = 0; night_then(self, day, lambda: new_day(self))
        else: save_game(s); refresh_env(self, True)
    def run(self):
        while True:
            mpos = map_pos(self.win_surf, pygame.mouse.get_pos())
            for ev in pygame.event.get(): handle_event(self, ev, mpos)
            render_frame(self, mpos); self.clock.tick(60)

if __name__ == '__main__':
    Game().run()
