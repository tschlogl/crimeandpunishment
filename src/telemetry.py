import sys, json, sys, time, traceback
from pathlib import Path
LOG_DIR = (Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent) / 'logs'
LOG_DIR.mkdir(exist_ok=True)
def log_event(event, **data):
    rec = {'ts': round(time.time(), 3), 'event': event, **data}
    with open(LOG_DIR / 'telemetry.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps(rec, ensure_ascii=False) + '\n')
def install_crash_hook():
    def _hook(exc_type, exc, tb):
        err = ''.join(traceback.format_exception(exc_type, exc, tb))
        log_event('CRASH', error=str(exc), trace=err)
        (LOG_DIR / 'crash.log').write_text(err, encoding='utf-8')
        sys.__excepthook__(exc_type, exc, tb)
    sys.excepthook = _hook
