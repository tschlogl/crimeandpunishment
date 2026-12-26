"""Gera as vozes em ingles das cenas (assets/audio/voz/<codigo>.ogg). So cria o que falta: mudou o texto em ingles, rode de novo.

Uso: python tools/vozes.py <pasta com kokoro.onnx e voices-v1.0.bin> [pasta do jogo]
Precisa de kokoro_onnx, soundfile e do ffmpeg. O codigo do arquivo vem do proprio texto (book.voice_id)."""
import json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / 'src'))
import book

# personagem: ({voz: peso}, velocidade)
CAST = {'': ({'bm_lewis': 1}, 0.92), 'eu': ({'bm_fable': 1}, 0.96), 'porfiry': ({'bm_george': 1}, 1.04), 'svidrigailov': ({'bm_daniel': .5, 'am_onyx': .5}, 0.92), 'sonya': ({'bf_lily': 1}, 0.88),
        'dunya': ({'bf_emma': 1}, 0.96), 'pulcheria': ({'bf_alice': 1}, 0.92), 'katerina': ({'bf_isabella': 1}, 1.08), 'razumikhin': ({'am_fenrir': 1}, 1.08), 'zametov': ({'am_liam': 1}, 1.0), 'luzhin': ({'am_eric': 1}, 0.92),
        'marmeladov': ({'am_santa': 1}, 0.86), 'ilya': ({'am_onyx': 1}, 1.1), 'volkov': ({'am_adam': 1}, 1.0), 'nikolai': ({'am_puck': 1}, 0.9), 'stranger': ({'am_onyx': 1}, 0.78), 'lebezyatnikov': ({'am_echo': 1}, 1.06),
        'polenka': ({'af_sky': 1}, 1.0), 'crowd': ({'af_sarah': 1}, 1.04), 'clerk': ({'bm_daniel': 1}, 1.0), 'vendor': ({'am_puck': 1}, 1.06), 'nastasya': ({'af_bella': 1}, 1.02), 'dreamer': ({'am_michael': .6, 'bm_fable': .4}, 0.94),
        'mole': ({'bm_daniel': .6, 'am_adam': .4}, 1.04), 'prince': ({'am_liam': .5, 'bm_fable': .5}, 0.86), 'hermann': ({'am_santa': .5, 'bm_george': .5}, 0.9), 'akaky': ({'am_echo': 1}, 0.82), 'landlady': ({'af_kore': .5, 'bf_alice': .5}, 0.9)}


def spoken(step):
    if step['t'] == 'line': yield step['who'], step['tx'][1]
    elif step['t'] == 'choice':
        for o in step['opts']: yield from ((r['who'], r['tx'][1]) for r in o['reply'])
    else: yield from ((r['who'], r['tx'][1]) for r in step['win'] + step['lose'])


def everything():
    for sc in book.SCENES.values():
        for st in sc['steps']: yield from spoken(st)
    for who, d in json.loads((ROOT / 'data' / 'gossip.json').read_text(encoding='utf-8')).items():
        for t in d['hello'] + [d['dry']] + [n['tx'] for n in d['news']] + ([d['gift']['tx']] if d.get('gift') else []): yield who, t[1]


if __name__ == '__main__':
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    src = Path(sys.argv[1]); out = ROOT / 'assets' / 'audio' / 'voz'; out.mkdir(parents=True, exist_ok=True); k = Kokoro(str(src / 'kokoro.onnx'), str(src / 'voices-v1.0.bin'))
    style = {w: sum(k.get_voice_style(v) * p for v, p in mix.items()) for w, (mix, _) in CAST.items()}; todo = {book.voice_id(w, t): (w, t) for w, t in everything()}; n = 0
    for old in out.glob('*.ogg'):
        if old.stem not in todo: print('sem uso:', old.name)
    for vid, (w, t) in todo.items():
        f = out / f'{vid}.ogg'
        if f.exists(): continue
        a, rate = k.create(t.replace('"', ''), voice=style[w].astype(np.float32), speed=CAST[w][1], lang='en-gb'); tmp = Path(tempfile.gettempdir()) / f'{vid}.wav'; sf.write(str(tmp), a, rate)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-af', 'highpass=f=60,loudnorm=I=-18:TP=-2', '-ar', '24000', '-ac', '1', '-c:a', 'libvorbis', '-q:a', '3', str(f)], check=True); os.remove(tmp); n += 1
        if n % 25 == 0: print(n, 'de', len(todo), flush=True)
    print('prontas', n, 'total', len(todo))
