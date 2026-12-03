# -*- coding: utf-8 -*-
"""Rehber HTML dosyalarından yapılandırılmış JSON veri katmanı üretir.

Çıktılar:
  - data/iller/<Il>.json     : 81 il birleşik mekan verisi (tek doğruluk kaynağı)
  - data/ilce_listesi.json   : 681 rehber dosyasının özet/bbox/kapsama meta dizini
  - rehberler.json           : rehber dosya listesi (isteğe bağlı --indeks ile)
  - ozet.json                : dosya -> mekan sayısı (isteğe bağlı --indeks ile)

Kullanım (LocalRadar kökünden):
  python veri_cikar.py
  python veri_cikar.py --indeks
"""
import argparse
import os
import re
import time

from ortak import (
    DATA_ILCE_LISTESI,
    DATA_IL_KLASOR,
    REHBER_KLASOR,
    REPO_KOK,
    guvenli_json_yaz,
    html_const_v_oku,
    il_adi_duzelt,
)

_TARIH_RE = re.compile(r"(\d{2}\.\d{2}\.\d{4})")
_PID_RE = re.compile(r"!1s([^!]+)")


def _pid(link):
    m = _PID_RE.search(link or "")
    return m.group(1) if m else (link or "")


def _tarih_bul(html_metin):
    m = _TARIH_RE.search(html_metin[-4000:]) or _TARIH_RE.search(html_metin[:4000])
    return m.group(1) if m else time.strftime("%d.%m.%Y")


def cikar(rehber_klasoru=REHBER_KLASOR, indeks_guncelle=False):
    os.makedirs(DATA_IL_KLASOR, exist_ok=True)
    dosyalar = sorted(
        (f for f in os.listdir(rehber_klasoru) if f.lower().endswith(".html")),
        key=str.lower,
    )

    il_say = 0
    toplam_il_mekan = 0
    ham_kayitlar = {}
    meta_ad = {}
    ozet = {}

    for f in dosyalar:
        yol = os.path.join(rehber_klasoru, f)
        ham_ad, v = html_const_v_oku(yol)
        if v is None:
            continue
        ogeler = v.get("I", [])
        ham_kayitlar[f] = ogeler
        meta_ad[f] = ham_ad or os.path.splitext(f)[0]
        ozet[f] = sum(1 for x in ogeler if isinstance(x.get("l"), str) and x["l"].startswith("http"))

        if f.endswith("-Tum-Ilceler.html"):
            slug = f[:-len("-Tum-Ilceler.html")]
            il_adi = il_adi_duzelt(ham_ad, slug)
            with open(yol, encoding="utf-8", errors="ignore") as fh:
                tarih = _tarih_bul(fh.read())
            il_veri = {
                "schema_version": 1,
                "il": il_adi,
                "slug": slug,
                "guncelleme": tarih,
                "O": v.get("O", {}),
                "I": ogeler,
            }
            guvenli_json_yaz(os.path.join(DATA_IL_KLASOR, f"{slug}.json"), il_veri)
            il_say += 1
            toplam_il_mekan += len(ogeler)

    tum_dosyalar = {f for f in ham_kayitlar if f.endswith("-Tum-Ilceler.html")}
    bireysel_pidler = set()
    for f, ogeler in ham_kayitlar.items():
        if f not in tum_dosyalar:
            for x in ogeler:
                if x.get("e") is not None and x.get("b") is not None and not x.get("u"):
                    bireysel_pidler.add(_pid(x.get("l")))

    ilce_listesi = []
    for f in dosyalar:
        ogeler = ham_kayitlar.get(f)
        if ogeler is None:
            continue
        koordlu = [x for x in ogeler if x.get("e") is not None and x.get("b") is not None and not x.get("u")]
        if koordlu:
            lats = [x["e"] for x in koordlu]
            lons = [x["b"] for x in koordlu]
            bbox = [round(min(lats), 4), round(min(lons), 4), round(max(lats), 4), round(max(lons), 4)]
        else:
            bbox = None
        tum_mu = f in tum_dosyalar
        kap = 1.0
        if tum_mu and koordlu:
            ids = [_pid(x.get("l")) for x in koordlu]
            kap = round(sum(i in bireysel_pidler for i in ids) / len(ids), 3)
        ilce_listesi.append({
            "f": f,
            "slug": os.path.splitext(f)[0],
            "ad": meta_ad[f],
            "n": ozet[f],
            "n_koord": len(koordlu),
            "b": bbox,
            "k": os.path.getsize(os.path.join(rehber_klasoru, f)) // 1024,
            "t": 1 if tum_mu else 0,
            "kap": kap,
        })

    guvenli_json_yaz(DATA_ILCE_LISTESI, {"schema_version": 1, "rehberler": ilce_listesi})

    if indeks_guncelle:
        guvenli_json_yaz(os.path.join(REPO_KOK, "rehberler.json"), dosyalar, indent=2)
        guvenli_json_yaz(os.path.join(REPO_KOK, "ozet.json"), ozet)

    print(
        f"Tamamlandi: {il_say} il JSON ({toplam_il_mekan:,} mekan) -> data/iller/ | "
        f"{len(ilce_listesi)} rehber kaydi -> data/ilce_listesi.json"
    )
    return il_say, len(ilce_listesi), ozet


def main():
    p = argparse.ArgumentParser(description="Rehber HTML dosyalarından JSON veri katmanı çıkarır.")
    p.add_argument("--rehberler", default=REHBER_KLASOR, help="Rehber HTML klasörü")
    p.add_argument("--indeks", action="store_true", help="rehberler.json ve ozet.json dosyalarını da yenile")
    args = p.parse_args()
    cikar(args.rehberler, indeks_guncelle=args.indeks)


if __name__ == "__main__":
    main()
