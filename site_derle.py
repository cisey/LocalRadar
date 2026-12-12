# -*- coding: utf-8 -*-
"""LocalRadar — Tam Site Derleyici ve Yayın Paketleyici (`site_derle.py`).

`data/iller/*.json` (Şema v2) tek doğruluk kaynağından tüm statik siteyi
bağımlılık sırasına (DAG) göre üretir, SEO/sitemap etiketlerini uygular,
yalnızca yayına girecek dosyaları `_site/` klasöründe toplar ve bütünlük
kontrollerinden geçirir.

Kullanım (LocalRadar kökünden):
  python site_derle.py --cikti _site
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

from ortak import DATA_IL_KLASOR, REPO_KOK
import rehber_uret

# Aşama 2A: Birbirinden bağımsız keşif/veri üreticileri (paralel çalışabilir)
BAGIMSIZ_BETIKLER = [
    "indeks_uret.py",
    "ara_uret.py",
    "ulusal_uret.py",
    "gizli_uret.py",
    "ustalar_uret.py",
    "imza_uret.py",
    "ilce_uret.py",
    "dna_uret.py",
    "kumeler_uret.py",
    "yol_uret.py",
    "mahalle_uret.py",
    "kesfet_uret.py",
]

# Aşama 2B: Aşama 2A çıktılarını okuyan özet sayfaları (sıralı çalışır)
BAGIMLI_BETIKLER = [
    "enler_uret.py",  # ustalar.html okur
    "il_uret.py",     # rehberler/, populer/, gizli, ilce, ulusal, ustalar, imza okur
]

# Kök klasörden `_site/` içine kopyalanacak herkese açık dosyalar
YAYIN_KOK_DOSYALAR = [
    "index.html",
    "harita.html",
    "bolge.html",
    "yakinimda.html",
    "puanlama.html",
    "gizlilik.html",
    "404.html",
    "kesfet.html",
    "ara.html",
    "ara_veri.json",
    "ulusal.html",
    "gizli.html",
    "ustalar.html",
    "imza.html",
    "ilce.html",
    "dna.html",
    "kumeler.html",
    "yol.html",
    "enler.html",
    "il.html",
    "il.htm",
    "mahalle.html",
    "rehberler.json",
    "ozet.json",
    "populer.json",
    "rehber_indeks.json",
    "sitemap.xml",
    "robots.txt",
    "manifest.json",
    "nav.js",
    "sw.js",
    "ikon-192.png",
    "ikon-512.png",
]

YAYIN_KLASORLER = [
    "rehberler",
    "populer",
    "mahalle",
    "arama_veri",
]

PAKET_ISARETI = ".localradar-yayin"
PAKET_KIMLIGI = "LocalRadar yayın paketi\n"


def _json_oku(yol):
    with open(yol, encoding="utf-8") as dosya:
        return json.load(dosya)


def _betik_calistir(betik_adi, cwd=REPO_KOK):
    t0 = time.time()
    p = subprocess.run(
        [sys.executable, betik_adi],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    sure = time.time() - t0
    if p.returncode != 0:
        raise RuntimeError(
            f"{betik_adi} basarisiz oldu (kod {p.returncode}):\nSTDOUT:\n{p.stdout}\nSTDERR:\n{p.stderr}"
        )
    ozet_satir = (p.stdout.strip().splitlines() or ["tamam"])[0]
    return betik_adi, sure, ozet_satir


def site_dogrula(hedef_kok):
    """Üretilen `_site/` paketinin eksiksiz ve tutarlı olduğunu doğrular."""
    eksikler = []
    for ad in YAYIN_KOK_DOSYALAR:
        yol = os.path.join(hedef_kok, ad)
        if not os.path.isfile(yol) or os.path.getsize(yol) == 0:
            eksikler.append(ad)
    if eksikler:
        raise RuntimeError(f"Yayin paketinde eksik veya bos kok dosyalar var: {eksikler}")

    kok = Path(hedef_kok)
    rehberler_liste = _json_oku(kok / "rehberler.json")
    populer_liste = _json_oku(kok / "populer.json")

    rehber_dosyalar = [f for f in os.listdir(os.path.join(hedef_kok, "rehberler")) if f.endswith(".html")]
    populer_dosyalar = [f for f in os.listdir(os.path.join(hedef_kok, "populer")) if f.endswith(".html")]
    mahalle_dosyalar = [f for f in os.listdir(os.path.join(hedef_kok, "mahalle")) if f.endswith(".json")]

    if len(rehber_dosyalar) != len(rehberler_liste) or len(rehber_dosyalar) < 680:
        raise RuntimeError(
            f"Rehber sayisi tutarsiz: klasor={len(rehber_dosyalar)}, rehberler.json={len(rehberler_liste)}"
        )
    if len(populer_dosyalar) != len(populer_liste) or len(populer_dosyalar) < 250:
        raise RuntimeError(
            f"Populer sayfa sayisi tutarsiz: klasor={len(populer_dosyalar)}, populer.json={len(populer_liste)}"
        )
    if len(mahalle_dosyalar) < 80:
        raise RuntimeError(f"Mahalle JSON sayisi eksik: {len(mahalle_dosyalar)}")

    populer_hedefler = [ad.replace("-Tum-Ilceler.html", ".html") for ad in populer_liste]
    if set(rehberler_liste) != set(rehber_dosyalar) or set(populer_hedefler) != set(populer_dosyalar):
        raise RuntimeError("Rehber veya Neler Yenir dizinindeki dosya adları yayın paketiyle eşleşmiyor.")
    indeks = _json_oku(kok / "rehber_indeks.json")
    kayip = {satir["f"] for satir in indeks} - set(rehber_dosyalar)
    if kayip:
        raise RuntimeError(f"Konum dizininde eksik rehberler: {sorted(kayip)}")
    adresler = ElementTree.parse(kok / "sitemap.xml").findall("./{*}url/{*}loc")
    if not adresler:
        raise RuntimeError("Sitemap içinde yayın adresi yok.")
    for etiket in adresler:
        adres = urlsplit(etiket.text or "")
        yol = unquote(adres.path)
        if adres.scheme != "https" or adres.netloc != "cisey.github.io" or not yol.startswith("/LocalRadar/"):
            raise RuntimeError(f"Sitemap adresi geçersiz: {etiket.text}")
        hedef = kok / (yol.removeprefix("/LocalRadar/") or "index.html")
        if not hedef.resolve().is_relative_to(kok.resolve()) or not hedef.is_file():
            raise RuntimeError(f"Sitemap hedefi bulunamadı: {etiket.text}")

    # Sızıntı kontrolü: kaynak/üretim dosyaları `_site/` içinde olmamalı
    yasak = [f for f in os.listdir(hedef_kok) if f.endswith(".py") or f in ("data", "templates")]
    if yasak:
        raise RuntimeError(f"Yayin paketine kaynak dosya sizdi: {yasak}")

    return len(rehber_dosyalar), len(populer_dosyalar), len(mahalle_dosyalar)


def _yayin_hedefi(klasor):
    yol = Path(os.path.abspath(klasor))
    hedef = yol.resolve()
    depo = Path(REPO_KOK).resolve()
    if yol != hedef or depo.is_relative_to(hedef):
        raise ValueError(f"Güvenli olmayan yayın klasörü: {yol}")
    if hedef.is_relative_to(depo):
        ust_klasor = hedef.relative_to(depo).parts[0]
        if ust_klasor.startswith(".") or ust_klasor in (*YAYIN_KLASORLER, "data", "templates"):
            raise ValueError(f"Yayın klasörü kaynak diziniyle çakışıyor: {hedef}")
    if hedef.exists():
        isaret = hedef / PAKET_ISARETI
        if isaret.is_symlink() or not isaret.is_file() or isaret.read_text(encoding="utf-8") != PAKET_KIMLIGI:
            raise ValueError(f"Var olan klasör LocalRadar yayın paketi olarak işaretlenmemiş: {hedef}")
    return hedef


def _il_onizlemesini_uret(paket):
    """Tam il rehberini güncel verileriyle ayrı bir test sayfasında göster."""
    rehber = (paket / "il.html").read_text(encoding="utf-8")
    css = (Path(REPO_KOK) / "il_onizleme.css").read_text(encoding="utf-8")
    degisiklikler = (
        ("<head>", '<head><meta name="robots" content="noindex">'),
        ("</style>", f"</style><style>\n{css}</style>"),
        ('<html lang="tr">', '<html lang="tr" data-tema="light">'),
        (
            '<h1>📍 İl</h1>\n<p class="ac" id="ac"></p>',
            '<div class="atlas-preview-hero"><p class="atlas-preview-kicker">'
            'Lezzet Atlası · İl rehberi</p><h1>İl seç</h1><p class="ac" id="ac"></p></div>',
        ),
        ('q=param.get("il")||""', 'q=param.get("il")||"Gaziantep"'),
        ('location.href="il.html?il="', 'location.href="test.html?il="'),
        ('textContent="📍 "+cur.il', 'textContent=cur.il'),
    )
    for eski, yeni in degisiklikler:
        rehber = rehber.replace(eski, yeni, 1)
    (paket / "test.html").write_text(rehber, encoding="utf-8")


def _paketle(hedef):
    hedef.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".localradar-", dir=hedef.parent) as gecici:
        paket = Path(gecici) / "paket"
        paket.mkdir()
        for ad in YAYIN_KOK_DOSYALAR:
            shutil.copy2(Path(REPO_KOK) / ad, paket / ad)
        _il_onizlemesini_uret(paket)
        for ad in ("cerez.js", "CNAME"):
            kaynak = Path(REPO_KOK) / ad
            if kaynak.is_file():
                shutil.copy2(kaynak, paket / ad)
        for ad in YAYIN_KLASORLER:
            if ad == "arama_veri":
                (paket / ad).mkdir()
                il_nolari = {r[3] for r in _json_oku(paket / "ara_veri.json")["y"]}
                for il_no in il_nolari:
                    dosya = Path(ad) / f"{il_no}.json"
                    shutil.copy2(Path(REPO_KOK) / dosya, paket / dosya)
            else:
                shutil.copytree(Path(REPO_KOK) / ad, paket / ad)
        (paket / ".nojekyll").touch()
        (paket / PAKET_ISARETI).write_text(PAKET_KIMLIGI, encoding="utf-8")
        sayilar = site_dogrula(paket)

        # Doğrulama bitene kadar önceki yayını hazır tut.
        kilit = hedef.parent / f".{hedef.name}.localradar-kilit"
        with kilit.open("x", encoding="utf-8"):
            pass
        try:
            _yayin_hedefi(hedef)
            onceki = Path(gecici + "-onceki")
            if hedef.exists():
                hedef.rename(onceki)
            try:
                paket.rename(hedef)
            except BaseException:
                if onceki.exists():
                    onceki.rename(hedef)
                raise
            if onceki.exists():
                onceki.rename(Path(gecici) / "onceki")
        finally:
            kilit.unlink()
    return sayilar


def site_derle(cikti_klasoru=None, is_parcacigi=4):
    hedef = _yayin_hedefi(cikti_klasoru) if cikti_klasoru else None
    t_bas = time.time()
    print("=== [1/5] JSON kaynagindan rehberler + 'Neler yenir?' + dizinler derleniyor ===")
    r_say, il_p, ilce_p = rehber_uret.derle(
        il_klasoru=DATA_IL_KLASOR,
        hedef_kok=REPO_KOK,
        rehber_uret_aktif=True,
        populer_uret_aktif=True,
        indeks_guncelle=True,
    )
    print(f"   -> {r_say} rehber HTML, {il_p + ilce_p} populer HTML hazir ({time.time() - t_bas:.1f} sn)")

    print("=== [2/5] Turkiye geneli kesif sayfalari paralel uretiliyor ===")
    with ThreadPoolExecutor(max_workers=max(1, is_parcacigi)) as havuz:
        gelecekler = {havuz.submit(_betik_calistir, b): b for b in BAGIMSIZ_BETIKLER}
        for fut in as_completed(gelecekler):
            ad, sure, satir = fut.result()
            print(f"   -> {ad:18s} ({sure:4.1f} sn): {satir[:80]}")

    print("=== [3/5] Bagimli ozet sayfalari (enler + il) uretiliyor ===")
    for b in BAGIMLI_BETIKLER:
        ad, sure, satir = _betik_calistir(b)
        print(f"   -> {ad:18s} ({sure:4.1f} sn): {satir[:80]}")

    print("=== [4/5] SEO etiketleri, JSON-LD, sitemap.xml ve robots.txt uretiliyor ===")
    ad, sure, satir = _betik_calistir("seo_ekle.py")
    print(f"   -> {ad:18s} ({sure:4.1f} sn): {satir[:80]}")

    if hedef is not None:
        print(f"=== [5/5] Temiz yayin paketi hazirlaniyor: {hedef} ===")
        n_r, n_p, n_m = _paketle(hedef)
        toplam_sure = time.time() - t_bas
        print(
            f"TAMAMLANDI ({toplam_sure:.1f} sn): _site dogrulandi -> "
            f"{len(YAYIN_KOK_DOSYALAR)} kok dosya, {n_r} rehber, {n_p} populer, {n_m} mahalle JSON"
        )
    else:
        print(f"TAMAMLANDI ({time.time() - t_bas:.1f} sn): yerinde derleme bitti.")


def main():
    p = argparse.ArgumentParser(description="LocalRadar tam site derleyici ve GitHub Pages paketleyici.")
    p.add_argument("--cikti", default="_site", help="Yayın paketinin yazılacağı klasör (varsayılan: _site)")
    p.add_argument("--yerinde", action="store_true", help="Ayrı _site paketi oluşturmadan yalnızca yerinde derle")
    p.add_argument("--paralel", type=int, default=4, help="Paralel keşif betiği sayısı")
    args = p.parse_args()
    site_derle(cikti_klasoru=None if args.yerinde else args.cikti, is_parcacigi=args.paralel)


if __name__ == "__main__":
    main()
