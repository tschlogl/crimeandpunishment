import pygame
from i18n import I18n
from resources import ResourceManager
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
from settings_manager import SettingsManager
from telemetry import install_crash_hook
from game_actions import W, H, apply_display, map_pos
from event_handlers import handle_event
from game_renderer import render_frame

class Game:
    def __init__(self):
        install_crash_hook(); pygame.init(); pygame.mixer.init()
        self.cfg = SettingsManager(); self.win_surf = apply_display(self.cfg)
        self.screen = pygame.Surface((W, H)); pygame.display.set_caption('Crime and Punishment')
        self.win_surf.fill((20, 18, 16)); pygame.display.flip(); pygame.event.pump()
        self.clock = pygame.time.Clock(); self.i18n = I18n(self.cfg.lang)
        self.res = ResourceManager(); self.res.play_music('main_theme')
        self.cfg.apply(self.res); self.state = None
        self.v_exp = ExplorationView(self.res, self.i18n); self.v_dia = DialogueView(self.res, self.i18n)
        self.v_inv = InventoryView(self.res, self.i18n); self.v_menu = MenuView(self.res, self.i18n)
        self.v_mod = ModalView(self.res, self.i18n); self.v_intro = IntroView(self.res, self.i18n)
        self.v_opt = OptionsView(self.res, self.i18n); self.v_prof = ProfileView(self.res, self.i18n)
        self.v_jrn = JournalView(self.res, self.i18n); self.v_books = BooksView(self.res, self.i18n); self.v_ach = AchievementsView(self.res, self.i18n)
        self.v_map = MapView(self.res, self.i18n); self.v_srch = SearchView(self.res, self.i18n)
        self.opt_return = self.sub_return = self.books_return = 'MENU'
        self.mode, self.toast, self.toast_until = 'MENU', '', 0
        self.fade_ts, self.fade_next, self.last_book = 0, None, None
    def notify(self, msg):
        self.toast, self.toast_until = msg, pygame.time.get_ticks() + 3500
    def run(self):
        while True:
            mpos = map_pos(self.win_surf, pygame.mouse.get_pos())
            for ev in pygame.event.get(): handle_event(self, ev, mpos)
            render_frame(self, mpos); self.clock.tick(60)

if __name__ == '__main__':
    Game().run()
