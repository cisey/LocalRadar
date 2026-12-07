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
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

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
]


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

    rehberler_liste = json.load(open(os.path.join(hedef_kok, "rehberler.json"), encoding="utf-8"))
    populer_liste = json.load(open(os.path.join(hedef_kok, "populer.json"), encoding="utf-8"))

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

    # Sızıntı kontrolü: kaynak/üretim dosyaları `_site/` içinde olmamalı
    yasak = [f for f in os.listdir(hedef_kok) if f.endswith(".py") or f in ("data", "templates")]
    if yasak:
        raise RuntimeError(f"Yayin paketine kaynak dosya sizdi: {yasak}")

    return len(rehber_dosyalar), len(populer_dosyalar), len(mahalle_dosyalar)


def site_derle(cikti_klasoru=None, is_parcacigi=4):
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

    if cikti_klasoru:
        hedef = os.path.abspath(cikti_klasoru)
        if hedef == os.path.abspath(REPO_KOK):
            raise ValueError("--cikti klasoru depo koku ile ayni olamaz")
        print(f"=== [5/5] Temiz yayin paketi hazirlaniyor: {hedef} ===")
        if os.path.exists(hedef):
            shutil.rmtree(hedef)
        os.makedirs(hedef, exist_ok=True)

        for d_ad in YAYIN_KOK_DOSYALAR:
            shutil.copy2(os.path.join(REPO_KOK, d_ad), os.path.join(hedef, d_ad))
        # İsteğe bağlı statik dosyalar (ör. cerez.js veya CNAME varsa)
        for ek_ad in ("cerez.js", "CNAME"):
            ek_yol = os.path.join(REPO_KOK, ek_ad)
            if os.path.isfile(ek_yol):
                shutil.copy2(ek_yol, os.path.join(hedef, ek_ad))

        for kl in YAYIN_KLASORLER:
            kaynak_kl = os.path.join(REPO_KOK, kl)
            hedef_kl = os.path.join(hedef, kl)
            shutil.copytree(kaynak_kl, hedef_kl)

        with open(os.path.join(hedef, ".nojekyll"), "w", encoding="utf-8") as fh:
            fh.write("")

        n_r, n_p, n_m = site_dogrula(hedef)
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
