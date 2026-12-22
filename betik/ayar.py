"""Ortak ayarlar. Klasorun yolu yalnizca burada (KOK) belirlenir; Ansys betikleri YAKIT_KOK ortam degiskeninden okur."""
import ctypes, os, subprocess, time
from ctypes import wintypes
import psutil
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANSYS = os.environ.get("AWP_ROOT261", r"C:\Program Files\ANSYS Inc\v261")
IS = os.path.join(KOK, "is")          # Ansys calisma dosyalari (depoda yoktur)
VERI, SONUC, LOG, GORSEL, BETIK = (os.path.join(KOK, a) for a in ("veri", "sonuc", "log", "gorsel", "betik"))
for _d in (SONUC, LOG, GORSEL, os.path.join(IS, "geo"), os.path.join(IS, "cikti"), os.path.join(IS, "3b", "cikti")): os.makedirs(_d, exist_ok=True)

def pencereler(pidler):
    """Verilen sureclerin gorunur iletisim pencereleri (#32770): {hwnd: metin}."""
    u = ctypes.windll.user32; bul = {}
    T = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def metin(h):
        t = ctypes.create_unicode_buffer(1024); u.GetWindowTextW(h, t, 1024); return t.value
    def f(h, _):
        p = wintypes.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(p))
        c = ctypes.create_unicode_buffer(64); u.GetClassNameW(h, c, 64)
        if p.value in pidler and c.value == "#32770" and u.IsWindowVisible(h):
            ic = [metin(h)]
            def g(k, _): ic.append(metin(k)); return True
            u.EnumChildWindows(h, T(g), 0); bul[h] = " | ".join(x for x in ic if x)
        return True
    u.EnumWindows(T(f), 0); return bul

def kos(komut, log, ek=None, sure=600):
    """Programi sure siniriyla kosar. Log BITTI/HATA ile bitince, sure dolunca ya da 20 s acik kalan bir iletisim
    penceresi gorulunce yalniz bu cagrinin baslattigi surecler (agactan izlenir) kapatilir; neden log/surucu.log'a yazilir."""
    if os.path.exists(log): os.remove(log)
    ad = os.path.basename(log)
    def yaz(m):
        m = time.strftime("%H:%M:%S ") + ad + ": " + m; print(m, flush=True)
        with open(os.path.join(LOG, "surucu.log"), "a", encoding="utf-8") as f: f.write(m + "\n")
    cev = dict(os.environ, YAKIT_KOK=KOK, **(ek or {}))
    t0 = time.time(); son = None; durum = "LOG_BITMEDI"; ilk = {}; benim = {}
    p = subprocess.Popen(komut, env=cev, cwd=IS, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    kok = psutil.Process(p.pid); benim[p.pid] = kok
    while True:
        for q in list(benim.values()):
            try:
                for c in q.children(recursive=True): benim.setdefault(c.pid, c)
            except psutil.Error: pass
        try: s = open(log, encoding="utf-8", errors="replace").read().strip().splitlines()
        except OSError: s = []
        if s and s[-1] in ("BITTI", "HATA"): durum = s[-1]; son = son or time.time()
        if not any(q.is_running() for q in benim.values()) or p.poll() is not None and son: break
        if son and time.time() - son > 15: break
        w = pencereler({k for k, q in benim.items() if q.is_running()})
        ilk = {h: ilk.get(h, time.time()) for h in w}
        takili = [w[h] for h in w if time.time() - ilk[h] > 20]
        if takili: durum = "PENCERE"; yaz("iletisim penceresi isi durdurdu: " + " || ".join(takili)); break
        if time.time() - t0 > sure: durum = "SURE_DOLDU"; yaz(f"sure siniri ({sure} s) doldu"); break
        time.sleep(1)
    kalan = [q for q in benim.values() if q.is_running() and q.name().lower() != "ansyscl.exe"]   # ansyscl: ortak lisans istemcisi
    if kalan:
        _, kalan = psutil.wait_procs(kalan, timeout=0 if durum in ("PENCERE", "SURE_DOLDU") else 10)
        for q in kalan:
            try: yaz(f"kendi baslattigim surec kapatildi: {q.name()} ({q.pid})"); q.kill()
            except psutil.Error: pass
    yaz(f"{durum}, {time.time() - t0:.0f} s")
    return durum == "BITTI"

def spaceclaim(betik, log):
    return kos([os.path.join(ANSYS, "scdm", "SpaceClaim.exe"), "/RunScript=" + os.path.join(BETIK, betik), "/Headless=True",
                "/Splash=False", "/Welcome=False", "/ExitAfterScript=True"], os.path.join(LOG, log), sure=180)

def workbench(betik, log, ek=None, sure=600):
    return kos([os.path.join(ANSYS, "Framework", "bin", "Win64", "RunWB2.exe"), "-B", "-R", os.path.join(BETIK, betik)],
               os.path.join(LOG, log), ek, sure)
