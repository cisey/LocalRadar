# -*- coding: utf-8 -*-
"""Rehber HTML dosyalarından yapılandırılmış JSON veri katmanı (Şema v2) üretir
veya doğrudan `data/iller/*.json` katmanından dizin dosyalarını yeniler.

Çıktılar:
  - data/iller/<Il>.json     : 81 il birleşik mekan verisi + ilin tüm ilçe rehberleri (tek doğruluk kaynağı)
  - data/ilce_listesi.json   : 681 rehber dosyasının özet/merkez/bbox/kapsama meta dizini
  - rehberler.json           : rehber dosya listesi (isteğe bağlı --indeks ile)
  - ozet.json                : dosya -> mekan sayısı (isteğe bağlı --indeks ile)

Kullanım (LocalRadar kökünden):
  python veri_cikar.py                          # HTML'lerden data/iller/*.json + ilce_listesi.json üretir
  python veri_cikar.py --indeks                 # ek olarak rehberler.json ve ozet.json üretir
  python veri_cikar.py --sadece-indeks --indeks # HTML olmadan doğrudan data/iller/*.json'dan dizin üretir
"""
import argparse
import glob
import os
import time

from ortak import (
    DATA_ILCE_LISTESI,
    DATA_IL_KLASOR,
    REHBER_KLASOR,
    REPO_KOK,
    guvenli_json_yaz,
    html_meta_ve_v_oku,
    il_adi_duzelt,
    mekan_id,
    rehber_il_ilce_bul,
)

SCHEMA_VERSION = 2
_TAZE_ALANLAR = ("p", "y", "s", "u", "t", "f", "a", "w", "A", "S")


def _konum_ozeti(ogeler):
    """Koordinatlı ve puanlı mekanlardan `(n_koord, merkez, bbox)` hesaplar."""
    koordlu = [
        x for x in ogeler
        if isinstance(x.get("e"), (int, float))
        and isinstance(x.get("b"), (int, float))
        and not x.get("u")
    ]
    if not koordlu:
        return 0, None, None
    lats = [x["e"] for x in koordlu]
    lons = [x["b"] for x in koordlu]
    merkez = [round(sum(lats) / len(lats), 5), round(sum(lons) / len(lons), 5)]
    bbox = [round(min(lats), 4), round(min(lons), 4), round(max(lats), 4), round(max(lons), 4)]
    return len(koordlu), merkez, bbox


def _linkli_say(ogeler):
    return sum(1 for x in ogeler if isinstance(x.get("l"), str) and x["l"].startswith("http"))


def _kayit_birlestir(hedef, aday, varsayilan_ilce=None):
    """Aynı mekanın (`id`) iki kaydını tek doğruluk kaynağında birleştirir (veri kaybı olmadan)."""
    if not hedef.get("c") and (aday.get("c") or varsayilan_ilce):
        hedef["c"] = aday.get("c") or varsayilan_ilce
    hedef_m = hedef.get("m")
    aday_m = aday.get("m")
    if hedef_m in (None, "", "Bilinmiyor") and aday_m not in (None, "", "Bilinmiyor"):
        hedef["m"] = aday_m
    if hedef.get("e") is None and aday.get("e") is not None:
        hedef["e"] = aday["e"]
    if hedef.get("b") is None and aday.get("b") is not None:
        hedef["b"] = aday["b"]
    if (aday.get("y") or 0) > (hedef.get("y") or 0):
        for k in _TAZE_ALANLAR:
            if k in aday and aday[k] not in (None, ""):
                hedef[k] = aday[k]
            elif k in ("y", "u", "w", "s") and k in aday:
                hedef[k] = aday[k]


def _o_kapsa(o_baz, ogeler):
    """Rehberin `O` kategori ağacının, içindeki tüm mekanların `(A, S)` çiftlerini kapsamasını sağlar."""
    o_yeni = {ana: list(altlar) for ana, altlar in (o_baz or {}).items()}
    for x in ogeler:
        ana = x.get("A") or "Yemek"
        alt = x.get("S")
        if alt:
            liste = o_yeni.setdefault(ana, [])
            if alt not in liste:
                liste.append(alt)
    return o_yeni


def indeks_jsonlardan_uret(il_klasoru=DATA_IL_KLASOR, indeks_guncelle=False):
    """`data/iller/*.json` dosyalarından `data/ilce_listesi.json` (ve istenirse `rehberler.json`/`ozet.json`) üretir."""
    json_dosyalar = sorted(glob.glob(os.path.join(il_klasoru, "*.json")))
    ilce_listesi = []
    ozet = {}

    for yol in json_dosyalar:
        import json
        with open(yol, encoding="utf-8") as fh:
            d = json.load(fh)
        rehberler = d.get("rehberler") or {}
        for dosya_adi, r in rehberler.items():
            ozet[dosya_adi] = r.get("linkli_sayisi", r.get("mekan_sayisi", 0))
            ilce_listesi.append({
                "f": dosya_adi,
                "slug": r.get("slug") or os.path.splitext(dosya_adi)[0],
                "il": r.get("il") or d.get("il"),
                "ilce": r.get("ilce"),
                "ad": r.get("ad") or os.path.splitext(dosya_adi)[0],
                "baslik": r.get("baslik") or r.get("ad") or os.path.splitext(dosya_adi)[0],
                "guncelleme": r.get("guncelleme") or d.get("guncelleme") or "",
                "merkez": r.get("merkez"),
                "n": ozet[dosya_adi],
                "n_toplam": r.get("mekan_sayisi", ozet[dosya_adi]),
                "n_koord": r.get("koord_sayisi", 0),
                "b": r.get("bbox"),
                "k": r.get("boyut_kb", max(42, round(42 + r.get("mekan_sayisi", 0) * 0.35))),
                "t": 1 if r.get("tur") == "tum" else 0,
                "kap": r.get("kap", 1.0),
            })

    ilce_listesi.sort(key=lambda x: x["f"].lower())
    dosyalar = [x["f"] for x in ilce_listesi]
    ozet_sirali = {f: ozet[f] for f in dosyalar}

    guvenli_json_yaz(DATA_ILCE_LISTESI, {"schema_version": SCHEMA_VERSION, "rehberler": ilce_listesi})
    if indeks_guncelle:
        guvenli_json_yaz(os.path.join(REPO_KOK, "rehberler.json"), dosyalar, indent=2)
        guvenli_json_yaz(os.path.join(REPO_KOK, "ozet.json"), ozet_sirali)

    return len(json_dosyalar), len(ilce_listesi), ozet_sirali


def il_json_guncelle(
    il_slug,
    il_adi=None,
    tum_guncelleme=None,
    ilce_guncellemeleri=None,
    il_klasoru=DATA_IL_KLASOR,
    indeks_guncelle=True,
):
    """Tek bir ilin `data/iller/<il_slug>.json` dosyasını artımlı olarak günceller (Şema v2).

    `tum_guncelleme`: `{"dosya": "...-Tum-Ilceler.html", "ad": "...", "baslik": "...", "tarih": "...", "V": {"O": ..., "I": [...]}}`
    `ilce_guncellemeleri`: `[{"dosya": "Sahinbey.html", "ilce": "Şahinbey", "ad": "...", "baslik": "...", "tarih": "...", "V": {...}}, ...]`
    """
    import json
    os.makedirs(il_klasoru, exist_ok=True)
    il_adi = il_adi_duzelt(il_adi or il_slug, il_slug)
    j_yol = os.path.join(il_klasoru, f"{il_slug}.json")

    if os.path.isfile(j_yol):
        with open(j_yol, encoding="utf-8") as fh:
            mevcut = json.load(fh)
    else:
        mevcut = {
            "schema_version": SCHEMA_VERSION,
            "il": il_adi,
            "slug": il_slug,
            "guncelleme": time.strftime("%d.%m.%Y"),
            "O": {"Yemek": []},
            "I": [],
            "ek": [],
            "rehberler": {},
        }

    eski_havuz = {}
    for x in mevcut.get("ek", []):
        eski_havuz[mekan_id(x)] = x
    for x in mevcut.get("I", []):
        eski_havuz[mekan_id(x)] = x

    rehberler_sozluk = dict(mevcut.get("rehberler") or {})

    if tum_guncelleme is not None:
        v_tum = tum_guncelleme["V"]
        tum_liste = []
        tum_harita = {}
        for ham in v_tum.get("I", []):
            pid = mekan_id(ham)
            yeni = {"id": pid}
            yeni.update({k: v for k, v in ham.items() if k != "id"})
            if pid in eski_havuz:
                _kayit_birlestir(yeni, eski_havuz[pid])
            tum_liste.append(yeni)
            tum_harita[pid] = yeni
        tum_baz_o = v_tum.get("O") or mevcut.get("O") or {"Yemek": []}
        tum_tarih = tum_guncelleme.get("tarih") or time.strftime("%d.%m.%Y")
        tum_dosya = tum_guncelleme.get("dosya") or f"{il_slug}-Tum-Ilceler.html"
        tum_ad = tum_guncelleme.get("ad") or il_adi
        tum_baslik = tum_guncelleme.get("baslik") or f"{il_adi} · Tüm İlçeler"
    else:
        tum_liste = []
        tum_harita = {}
        for ham in mevcut.get("I", []):
            pid = mekan_id(ham)
            yeni = {"id": pid}
            yeni.update({k: v for k, v in ham.items() if k != "id"})
            tum_liste.append(yeni)
            tum_harita[pid] = yeni
        tum_dosya = f"{il_slug}-Tum-Ilceler.html"
        eski_tum_meta = rehberler_sozluk.get(tum_dosya) or {}
        tum_baz_o = eski_tum_meta.get("O") or mevcut.get("O") or {"Yemek": []}
        tum_tarih = eski_tum_meta.get("guncelleme") or mevcut.get("guncelleme") or time.strftime("%d.%m.%Y")
        tum_ad = eski_tum_meta.get("ad") or il_adi
        tum_baslik = eski_tum_meta.get("baslik") or f"{il_adi} · Tüm İlçeler"

    ek_liste = []
    ek_harita = {}
    for ham in mevcut.get("ek", []):
        pid = mekan_id(ham)
        if pid not in tum_harita:
            yeni = {"id": pid}
            yeni.update({k: v for k, v in ham.items() if k != "id"})
            ek_liste.append(yeni)
            ek_harita[pid] = yeni

    for ik in (ilce_guncellemeleri or []):
        v_ilce = ik["V"]
        ilce_adi = ik.get("ilce")
        ids = []
        for ham in v_ilce.get("I", []):
            pid = mekan_id(ham)
            ids.append(pid)
            temiz_ham = {k: v for k, v in ham.items() if k != "id"}
            if pid in tum_harita:
                _kayit_birlestir(tum_harita[pid], temiz_ham, varsayilan_ilce=ilce_adi)
            elif pid in ek_harita:
                _kayit_birlestir(ek_harita[pid], temiz_ham, varsayilan_ilce=ilce_adi)
            else:
                yeni = {"id": pid}
                yeni.update(temiz_ham)
                if not yeni.get("c") and ilce_adi:
                    yeni["c"] = ilce_adi
                ek_liste.append(yeni)
                ek_harita[pid] = yeni

        havuz_gecici = {**ek_harita, **tum_harita}
        cozulen = [havuz_gecici[i] for i in ids if i in havuz_gecici]
        n_koord, merkez, bbox = _konum_ozeti(cozulen)
        dosya_adi = ik["dosya"]
        rehberler_sozluk[dosya_adi] = {
            "dosya": dosya_adi,
            "slug": os.path.splitext(dosya_adi)[0],
            "tur": "ilce",
            "il": il_adi,
            "ilce": ilce_adi,
            "ad": ik.get("ad") or ilce_adi or os.path.splitext(dosya_adi)[0],
            "baslik": ik.get("baslik") or f"{ilce_adi or os.path.splitext(dosya_adi)[0]} · Local Radar",
            "guncelleme": ik.get("tarih") or time.strftime("%d.%m.%Y"),
            "merkez": merkez,
            "bbox": bbox,
            "mekan_sayisi": len(cozulen),
            "linkli_sayisi": _linkli_say(cozulen),
            "koord_sayisi": n_koord,
            "boyut_kb": ik.get("boyut_kb") or max(42, round(42 + len(cozulen) * 0.35)),
            "kap": 1.0,
            "O": _o_kapsa(v_ilce.get("O") or {"Yemek": []}, cozulen),
            "ids": ids,
        }

    # Hiçbir ilçe rehberinin referans vermediği yetim ek kayıtları temizle
    kullanilan_ilce_idleri = set()
    for r in rehberler_sozluk.values():
        if r.get("tur") == "ilce":
            kullanilan_ilce_idleri.update(r.get("ids") or [])
    ek_liste = [x for x in ek_liste if x["id"] not in tum_harita and x["id"] in kullanilan_ilce_idleri]
    ek_harita = {x["id"]: x for x in ek_liste}
    havuz = {**ek_harita, **tum_harita}

    # İlin tüm mevcut ilçe rehberlerinin sayaç/merkez/O özetlerini güncel havuzdan tazele
    bireysel_koord_idler = set()
    for d_adi, r in list(rehberler_sozluk.items()):
        if r.get("tur") != "ilce":
            continue
        cozulen = [havuz[i] for i in (r.get("ids") or []) if i in havuz]
        for x in cozulen:
            if x.get("e") is not None and x.get("b") is not None and not x.get("u"):
                bireysel_koord_idler.add(x["id"])
        n_koord, merkez, bbox = _konum_ozeti(cozulen)
        r["mekan_sayisi"] = len(cozulen)
        r["linkli_sayisi"] = _linkli_say(cozulen)
        r["koord_sayisi"] = n_koord
        r["merkez"] = merkez
        r["bbox"] = bbox
        r["O"] = _o_kapsa(r.get("O") or {"Yemek": []}, cozulen)

    tum_o = _o_kapsa(tum_baz_o, tum_liste)
    n_koord_il, il_merkez, il_bbox = _konum_ozeti(tum_liste or ek_liste)
    if tum_liste or tum_dosya in rehberler_sozluk or tum_guncelleme is not None:
        koordlu_tum = [
            x for x in tum_liste
            if isinstance(x.get("e"), (int, float))
            and isinstance(x.get("b"), (int, float))
            and not x.get("u")
        ]
        kap = (
            round(sum(x["id"] in bireysel_koord_idler for x in koordlu_tum) / len(koordlu_tum), 3)
            if koordlu_tum else 1.0
        )
        eski_kb = (rehberler_sozluk.get(tum_dosya) or {}).get("boyut_kb")
        rehberler_sozluk[tum_dosya] = {
            "dosya": tum_dosya,
            "slug": os.path.splitext(tum_dosya)[0],
            "tur": "tum",
            "il": il_adi,
            "ilce": None,
            "ad": tum_ad,
            "baslik": tum_baslik,
            "guncelleme": tum_tarih,
            "merkez": il_merkez,
            "bbox": il_bbox,
            "mekan_sayisi": len(tum_liste),
            "linkli_sayisi": _linkli_say(tum_liste),
            "koord_sayisi": n_koord_il,
            "boyut_kb": eski_kb or max(42, round(42 + len(tum_liste) * 0.35)),
            "kap": kap,
            "O": tum_o,
        }

    sirali_rehberler = {k: rehberler_sozluk[k] for k in sorted(rehberler_sozluk, key=str.lower)}
    yeni_il_veri = {
        "schema_version": SCHEMA_VERSION,
        "il": il_adi,
        "slug": il_slug,
        "guncelleme": tum_tarih,
        "merkez": il_merkez,
        "bbox": il_bbox,
        "O": tum_o,
        "I": tum_liste,
        "ek": ek_liste,
        "rehberler": sirali_rehberler,
    }
    guvenli_json_yaz(j_yol, yeni_il_veri)
    if indeks_guncelle:
        indeks_jsonlardan_uret(il_klasoru=il_klasoru, indeks_guncelle=True)
    return j_yol


def cikar(rehber_klasoru=REHBER_KLASOR, il_klasoru=DATA_IL_KLASOR, indeks_guncelle=False):
    os.makedirs(il_klasoru, exist_ok=True)
    dosyalar = sorted(
        (f for f in os.listdir(rehber_klasoru) if f.lower().endswith(".html")),
        key=str.lower,
    )

    il_gruplari = {}
    eslesmeyen = []
    bireysel_pidler = set()

    for f in dosyalar:
        il_slug, il_adi, ilce_adi, tur = rehber_il_ilce_bul(f)
        if not il_slug:
            eslesmeyen.append(f)
            continue
        yol = os.path.join(rehber_klasoru, f)
        ad, baslik, tarih, boyut_kb, v = html_meta_ve_v_oku(yol)
        if v is None:
            continue
        tarih = tarih or time.strftime("%d.%m.%Y")
        ogeler = v.get("I", [])
        if tur == "ilce":
            for x in ogeler:
                if x.get("e") is not None and x.get("b") is not None and not x.get("u"):
                    bireysel_pidler.add(mekan_id(x))
        grup = il_gruplari.setdefault(il_slug, {"il_adi": il_adi, "tum": None, "ilceler": []})
        kayit = {
            "dosya": f,
            "ilce": ilce_adi,
            "ad": ad or os.path.splitext(f)[0],
            "baslik": baslik or ad or os.path.splitext(f)[0],
            "tarih": tarih,
            "boyut_kb": boyut_kb,
            "O": v.get("O", {}),
            "I": ogeler,
        }
        if tur == "tum":
            grup["il_adi"] = il_adi_duzelt(ad, il_slug)
            grup["tum"] = kayit
        else:
            grup["ilceler"].append(kayit)

    if eslesmeyen:
        raise RuntimeError(f"İli eşleştirilemeyen rehber dosyaları bulundu: {eslesmeyen}")

    il_say = 0
    toplam_tekil_mekan = 0
    toplam_ek_mekan = 0

    for il_slug in sorted(il_gruplari, key=str.lower):
        grup = il_gruplari[il_slug]
        il_adi = grup["il_adi"]
        tum_kayit = grup["tum"]
        ilce_kayitlar = sorted(grup["ilceler"], key=lambda r: r["dosya"].lower())

        tum_liste = []
        tum_harita = {}
        if tum_kayit:
            for ham in tum_kayit["I"]:
                pid = mekan_id(ham)
                yeni = {"id": pid}
                yeni.update(ham)
                tum_liste.append(yeni)
                tum_harita[pid] = yeni

        ek_liste = []
        ek_harita = {}
        for ik in ilce_kayitlar:
            for ham in ik["I"]:
                pid = mekan_id(ham)
                if pid in tum_harita:
                    _kayit_birlestir(tum_harita[pid], ham, varsayilan_ilce=ik["ilce"])
                elif pid in ek_harita:
                    _kayit_birlestir(ek_harita[pid], ham, varsayilan_ilce=ik["ilce"])
                else:
                    yeni = {"id": pid}
                    yeni.update(ham)
                    if not yeni.get("c") and ik["ilce"]:
                        yeni["c"] = ik["ilce"]
                    ek_liste.append(yeni)
                    ek_harita[pid] = yeni

        havuz = {}
        for x in ek_liste:
            havuz[x["id"]] = x
        for x in tum_liste:
            havuz[x["id"]] = x

        rehberler_sozluk = {}
        tum_o = _o_kapsa(tum_kayit["O"] if tum_kayit else {"Yemek": []}, tum_liste)
        n_koord_il, il_merkez, il_bbox = _konum_ozeti(tum_liste or ek_liste)

        if tum_kayit:
            koordlu_tum = [
                x for x in tum_liste
                if isinstance(x.get("e"), (int, float))
                and isinstance(x.get("b"), (int, float))
                and not x.get("u")
            ]
            kap = (
                round(sum(x["id"] in bireysel_pidler for x in koordlu_tum) / len(koordlu_tum), 3)
                if koordlu_tum else 1.0
            )
            rehberler_sozluk[tum_kayit["dosya"]] = {
                "dosya": tum_kayit["dosya"],
                "slug": os.path.splitext(tum_kayit["dosya"])[0],
                "tur": "tum",
                "il": il_adi,
                "ilce": None,
                "ad": tum_kayit["ad"],
                "baslik": tum_kayit["baslik"],
                "guncelleme": tum_kayit["tarih"],
                "merkez": il_merkez,
                "bbox": il_bbox,
                "mekan_sayisi": len(tum_liste),
                "linkli_sayisi": _linkli_say(tum_liste),
                "koord_sayisi": n_koord_il,
                "boyut_kb": tum_kayit["boyut_kb"],
                "kap": kap,
                "O": tum_o,
            }

        for ik in ilce_kayitlar:
            ids = [mekan_id(x) for x in ik["I"]]
            cozulen = [havuz[i] for i in ids if i in havuz]
            n_koord, merkez, bbox = _konum_ozeti(cozulen)
            rehberler_sozluk[ik["dosya"]] = {
                "dosya": ik["dosya"],
                "slug": os.path.splitext(ik["dosya"])[0],
                "tur": "ilce",
                "il": il_adi,
                "ilce": ik["ilce"],
                "ad": ik["ad"],
                "baslik": ik["baslik"],
                "guncelleme": ik["tarih"],
                "merkez": merkez,
                "bbox": bbox,
                "mekan_sayisi": len(cozulen),
                "linkli_sayisi": _linkli_say(cozulen),
                "koord_sayisi": n_koord,
                "boyut_kb": ik["boyut_kb"],
                "kap": 1.0,
                "O": _o_kapsa(ik["O"], cozulen),
                "ids": ids,
            }

        sirali_rehberler = {k: rehberler_sozluk[k] for k in sorted(rehberler_sozluk, key=str.lower)}
        il_veri = {
            "schema_version": SCHEMA_VERSION,
            "il": il_adi,
            "slug": il_slug,
            "guncelleme": tum_kayit["tarih"] if tum_kayit else (ilce_kayitlar[0]["tarih"] if ilce_kayitlar else time.strftime("%d.%m.%Y")),
            "merkez": il_merkez,
            "bbox": il_bbox,
            "O": tum_o,
            "I": tum_liste,
            "ek": ek_liste,
            "rehberler": sirali_rehberler,
        }
        guvenli_json_yaz(os.path.join(il_klasoru, f"{il_slug}.json"), il_veri)
        il_say += 1
        toplam_tekil_mekan += len(tum_liste) + len(ek_liste)
        toplam_ek_mekan += len(ek_liste)

    _, rehber_say, ozet = indeks_jsonlardan_uret(il_klasoru=il_klasoru, indeks_guncelle=indeks_guncelle)
    print(
        f"Tamamlandi (sema v{SCHEMA_VERSION}): {il_say} il JSON ({toplam_tekil_mekan:,} tekil mekan, "
        f"{toplam_ek_mekan} ilce-ek mekan) -> data/iller/ | {rehber_say} rehber kaydi -> data/ilce_listesi.json"
    )
    return il_say, rehber_say, ozet


def main():
    p = argparse.ArgumentParser(description="Rehber HTML dosyalarından JSON veri katmanı (Şema v2) çıkarır.")
    p.add_argument("--rehberler", default=REHBER_KLASOR, help="Rehber HTML klasörü")
    p.add_argument("--iller", default=DATA_IL_KLASOR, help="İl JSON çıktı klasörü")
    p.add_argument("--indeks", action="store_true", help="rehberler.json ve ozet.json dosyalarını da yenile")
    p.add_argument(
        "--sadece-indeks",
        action="store_true",
        help="HTML okumadan doğrudan mevcut data/iller/*.json katmanından ilce_listesi/rehberler/ozet üret",
    )
    args = p.parse_args()
    if args.sadece_indeks:
        il_s, r_s, _ = indeks_jsonlardan_uret(il_klasoru=args.iller, indeks_guncelle=args.indeks)
        print(f"Indeks guncellendi: {il_s} il JSON -> {r_s} rehber kaydi")
    else:
        cikar(args.rehberler, il_klasoru=args.iller, indeks_guncelle=args.indeks)


if __name__ == "__main__":
    main()
