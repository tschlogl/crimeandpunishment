import json, sys
from pathlib import Path
BASE = Path(sys._MEIPASS) if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent
class I18n:
    def __init__(self, lang='en'):
        self.lang, self.strings = lang, {}
        self.load(lang)
    def load(self, lang):
        self.lang = lang
        with open(BASE / 'i18n' / f'{lang}.json', 'r', encoding='utf-8') as f: self.strings = json.load(f)
    def t(self, key, **kw):
        txt = self.strings.get(key, key)
        return txt.format(**kw) if kw else txt
