"""O Windows guarda um mudo por aplicativo no Mixer de Volume. Aqui o jogo percebe isso e pode desfazer, a pedido do jogador."""
import os, sys, threading, time
import ctypes as C

_state = {'muted': False}


class GUID(C.Structure):
    _fields_ = [('a', C.c_uint32), ('b', C.c_uint16), ('c', C.c_uint16), ('d', C.c_ubyte * 8)]
    def __init__(self, s):
        import uuid; u = uuid.UUID(s); super().__init__(u.fields[0], u.fields[1], u.fields[2], (C.c_ubyte * 8)(*u.bytes[8:]))


def _call(p, idx, *args):
    """Chama o metodo idx da tabela de um objeto COM; argumentos ja em tipos ctypes."""
    vt = C.cast(p, C.POINTER(C.POINTER(C.c_void_p))).contents
    return C.WINFUNCTYPE(C.c_long, C.c_void_p, *[type(a) for a in args])(vt[idx])(p, *args)


def _get(p, idx, *args):
    out = C.c_void_p(); hr = _call(p, idx, *args, C.cast(C.byref(out), C.c_void_p)); return out if hr >= 0 and out else None


def _release(*ps):
    for p in ps:
        if p: _call(p, 2)


def _query(p, iid): g = GUID(iid); return _get(p, 0, C.cast(C.byref(g), C.c_void_p))


def _visit(unmute=False):
    """Percorre as sessoes de som deste processo na saida padrao. Retorna True se alguma esta muda."""
    ole = C.windll.ole32; en, muted = C.c_void_p(), False
    ole.CoCreateInstance.argtypes = [C.c_void_p, C.c_void_p, C.c_uint32, C.c_void_p, C.c_void_p]
    cl, ii = GUID('{BCDE0395-E52F-467C-8E3D-C4579291692E}'), GUID('{A95664D2-9614-4F35-A746-DE8DB63617E6}')
    if ole.CoCreateInstance(C.byref(cl), None, 23, C.byref(ii), C.byref(en)) < 0: return False
    dev = _get(en, 4, C.c_int(0), C.c_int(0)); mgr = lst = None
    if dev:
        g = GUID('{77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F}'); mgr = _get(dev, 3, C.cast(C.byref(g), C.c_void_p), C.c_uint32(23), C.c_void_p())
    if mgr: lst = _get(mgr, 5)
    if lst:
        n = C.c_int(); _call(lst, 3, C.cast(C.byref(n), C.c_void_p))
        for i in range(n.value):
            s = _get(lst, 4, C.c_int(i)); c2 = _query(s, '{bfb7ff88-7239-4fc9-8fa2-07c950be9c6d}') if s else None; pid = C.c_uint32()
            if c2 and _call(c2, 14, C.cast(C.byref(pid), C.c_void_p)) >= 0 and pid.value == os.getpid():
                v = _query(s, '{87CE5498-68D6-44E5-9215-6DA47EF883D8}'); m = C.c_int()
                if v:
                    _call(v, 6, C.cast(C.byref(m), C.c_void_p))
                    if m.value and unmute: _call(v, 5, C.c_int(0), C.c_void_p()); m.value = 0
                    muted = muted or bool(m.value); _release(v)
            _release(c2, s)
    _release(lst, mgr, dev, en); return muted


def _safe(unmute=False):
    try: C.windll.ole32.CoInitializeEx(None, 0); return _visit(unmute)
    except (OSError, ValueError, AttributeError): return False


def _loop():
    while True: _state['muted'] = _safe(); time.sleep(2.5)


def start():
    if sys.platform == 'win32' and os.environ.get('SDL_AUDIODRIVER') != 'dummy': threading.Thread(target=_loop, daemon=True).start()


def muted(): return _state['muted']


def unmute():
    t = threading.Thread(target=lambda: _state.update(muted=_safe(True)), daemon=True); t.start(); t.join(1.0)
