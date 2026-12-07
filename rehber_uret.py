# -*- coding: utf-8 -*-
"""LocalRadar — `data/iller/*.json` (Şema v2) kaynağından bağımsız HTML derleyicisi.

Harici hiçbir kütüphane gerektirmez (yalnızca Python standart kütüphanesi + `ortak.py`).
Hem masaüstünde önizleme üretmek hem de GitHub Actions içinde tüm siteyi derlemek için kullanılır.

Ürettikleri:
  - rehberler/*.html  : 81 il birleşik + 600+ ilçe rehberi (templates/rehber.html)
  - populer/*.html    : 81 il + uygun büyük/turistik ilçeler için 'Neler yenir?' (templates/populer.html)
  - populer.json      : 'Neler yenir?' üretilen rehberlerin listesi
  - (--indeks ile)    : data/ilce_listesi.json, rehberler.json, ozet.json

Kullanım (LocalRadar kökünden):
  python rehber_uret.py                          # tüm rehberler + popüler sayfaları
  python rehber_uret.py --indeks                 # ek olarak dizin JSON'larını da yeniler
  python rehber_uret.py --sadece-rehber          # yalnızca rehberler/*.html
  python rehber_uret.py --sadece-populer         # yalnızca populer/*.html + populer.json
  python rehber_uret.py --il Gaziantep           # yalnızca tek bir ilin sayfalarını üretir
  python rehber_uret.py --hedef-kok _site        # çıktıları _site/ altına yazar
"""
import argparse
import glob
import html
import json
import math
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

from ortak import (
    C,
    DATA_IL_KLASOR,
    REPO_KOK,
    guvenli_json_yaz,
    guvenli_yaz,
    il_adi_duzelt,
    il_rehber_coz,
    slug_temiz,
)
import veri_cikar

SABLON_KLASOR = os.path.join(REPO_KOK, "templates")
SITE_TABAN_URL = "https://cisey.github.io/LocalRadar/"
_SABLON_ONBELLEK = {}

BALIK_ALT = "Balık & Deniz Ürünleri"
POPULER_KATEGORILER = [
    "Döner & Kebap", "Çiğ Köfte", "Pide & Lahmacun", "Türk & Aile Restoranı",
    "Balık & Deniz Ürünleri", "Kahvaltı", "Fırın & Tatlı", "Kafe & Kahve",
    "Fast food & Burger & Pizza",
]
POPULER_KISA = {
    "Döner & Kebap": "🥙 Kebap", "Çiğ Köfte": "🌯 Çiğ köfte", "Pide & Lahmacun": "🍕 Pide",
    "Türk & Aile Restoranı": "🍲 Restoran", "Balık & Deniz Ürünleri": "🐟 Balık", "Kahvaltı": "🍳 Kahvaltı",
    "Fırın & Tatlı": "🍯 Tatlı", "Kafe & Kahve": "☕ Kafe", "Fast food & Burger & Pizza": "🍔 Fast food",
}
POPULER_MIN_PUAN = 4.0
POPULER_ILCE_MIN_MEKAN = 400
POPULER_ILCE_MIN_POPULER = 15
POPULER_ILCE_YORUM = 300
POPULER_ILCE_ZORUNLU = {
    "Safranbolu", "Urgup", "Avanos", "Selcuk", "Kas", "Ayvalik", "Foca", "Cesme",
    "Bodrum", "Marmaris", "Fethiye", "Amasra", "Sile", "Alacati", "Goreme", "Kekova",
}

_LEZZET = [
    ("beyran", "Beyran"), ("paca", "Paça"), ("katmer", "Katmer"), ("kusleme", "Küşleme"), ("ciger", "Ciğer"),
    ("kunefe", "Künefe"), ("baklava", "Baklava"), ("lahmacun", "Lahmacun"), ("kelle", "Kelle"),
    ("iskembe", "İşkembe"), ("corba", "Çorba"), ("durum", "Dürüm"), ("simit", "Simit"), ("borek", "Börek"),
    ("yuvalama", "Yuvalama"), ("ali nazik", "Ali Nazik"), ("kaburga", "Kaburga"), ("tantuni", "Tantuni"),
    ("ic kofte", "İçli köfte"), ("sikma", "Sıkma"), ("manti", "Mantı"), ("pide", "Pide"), ("kahvalti", "Kahvaltı"),
    ("kokorec", "Kokoreç"),
]
_BALIK_TUR = ("balik restoran", "deniz mahsul", "deniz urun", "kabuklu deniz")
_BALIK_AD = re.compile(
    r"\bbalikci|alabalik|\bbalik\s+(?:lokanta|restoran|restaurant|evi|ekmek|sofra|tava|izgara|"
    r"pisirici|meyhane|dunya|cesme|pazari|mutfak)|\bbalik\s*&|deniz\s*urun|deniz\s*mahsul"
)
_BALIK_TUR_ISARET = ("restor", "lokanta", "balik", "deniz", "meyhane", "kebap", "izgara", "yemek")
_YEMEK_DISI_TUR = re.compile(
    r"evcil hayvan|ayna dukkan|mutfak ekipman|ekipmanlari|produksiyon|isletme yonetimi|"
    r"danisman|egitim merkezi|parti planlay|organizasyon|toptanci"
)
_KIMLIK_RE = re.compile(r"!1s(0x[0-9a-f]+:0x[0-9a-f]+)|!19s(ChIJ[\w-]+)")


def _sablon_oku(ad, sablon_klasoru=SABLON_KLASOR):
    anahtar = (sablon_klasoru, ad)
    if anahtar not in _SABLON_ONBELLEK:
        with open(os.path.join(sablon_klasoru, ad), encoding="utf-8") as f:
            _SABLON_ONBELLEK[anahtar] = f.read()
    return _SABLON_ONBELLEK[anahtar]


def _ek_de(ad):
    """Bulunma eki: Gaziantep'te, Kilis'te, Hatay'da, İstanbul'da."""
    l = (ad or "").replace("İ", "i").replace("I", "ı").lower()
    unluler = "aıoueiöüâîû"
    son_unlu = next((c for c in reversed(l) if c in unluler), "e")
    arka = son_unlu in "aıouâû"
    son = l[-1:] or "e"
    t = "t" if (son in "fstkçşhp" and son not in unluler) else "d"
    return f"{ad}'{t}{'a' if arka else 'e'}"


def _ek_e(ad):
    """Yönelme eki: Gaziantep'e, İstanbul'a, Antalya'ya, İzmir'e, Bolu'ya."""
    l = (ad or "").replace("İ", "i").replace("I", "ı").lower()
    unluler = "aıoueiöüâîû"
    son_unlu = next((c for c in reversed(l) if c in unluler), "e")
    arka = son_unlu in "aıouâû"
    kayn = "y" if (l[-1:] in unluler) else ""
    return f"{ad}'{kayn}{'a' if arka else 'e'}"


def _populer_banner_html(populer_dosya):
    if not populer_dosya:
        return ""
    u = html.escape(f"../populer/{populer_dosya}", quote=True)
    return (
        f'<a href="{u}" style="display:flex;align-items:center;gap:12px;margin:12px 0 4px;'
        f'padding:14px 16px;border-radius:16px;background:var(--card);'
        f'background:color-mix(in srgb,var(--gold) 15%,var(--card));border:1.5px solid var(--gold);'
        f'color:var(--text);text-decoration:none;box-shadow:0 4px 14px rgba(180,120,20,.22)">'
        f'<span style="font-size:26px">🍽</span>'
        f'<span style="flex:1;line-height:1.25"><b style="display:block;font-size:16px">Burada neler yenir?</b>'
        f'<span style="font-size:12.5px;color:var(--muted)">Şehrin en çok sevilen yerleri · Misafir rehberi</span></span>'
        f'<b style="font-size:20px;color:var(--gold)">→</b></a>'
    )


def _balik_mi(ad, tur):
    t = C.fold(tur or "")
    if any(k in t for k in _BALIK_TUR):
        return True
    return bool(_BALIK_AD.search(C.fold(ad or ""))) and (not t or any(k in t for k in _BALIK_TUR_ISARET))


def _yemek_disi_mi(tur):
    return bool(_YEMEK_DISI_TUR.search(C.fold(tur or "")))


def _tekrarsiz(kayitlar):
    konum, cikti = {}, []
    for r in kayitlar:
        m = _KIMLIK_RE.search(r.get("l") or "")
        k = (m.group(1) or m.group(2)) if m else None
        if k is None:
            cikti.append(r)
        elif k not in konum:
            konum[k] = len(cikti)
            cikti.append(r)
        elif (r.get("y") or 0) > (cikti[konum[k]].get("y") or 0):
            cikti[konum[k]] = r
    return cikti


def _veri_temizle(veri):
    yemek = veri.get("O", {}).get("Yemek")
    ogeler = []
    for x in veri.get("I", []):
        if _yemek_disi_mi(x.get("t", "")):
            continue
        item = {k: v for k, v in x.items() if k != "id"}
        for k in ("n", "t"):
            v = item.get(k)
            if v and C._PUA.search(v):
                item[k] = C._PUA.sub("", v).strip()
        if yemek and "Türk & Aile Restoranı" in yemek:
            if item.get("A") == "Yemek" and item.get("S") != BALIK_ALT and _balik_mi(item.get("n", ""), item.get("t", "")):
                item["S"] = BALIK_ALT
        ogeler.append(item)
    ogeler = _tekrarsiz(ogeler)
    o_dict = {k: list(v) for k, v in veri.get("O", {}).items()}
    if yemek and "Türk & Aile Restoranı" in yemek and BALIK_ALT not in o_dict.get("Yemek", []):
        if any(x.get("S") == BALIK_ALT for x in ogeler):
            yeni_yemek = list(o_dict["Yemek"])
            yeni_yemek.insert(yeni_yemek.index("Türk & Aile Restoranı") + 1, BALIK_ALT)
            o_dict["Yemek"] = yeni_yemek
    return {"O": o_dict, "I": ogeler}


def _seo_blok(url, baslik, aciklama, tur="website"):
    d = html.escape(aciklama, quote=True)
    t = html.escape(baslik, quote=True)
    return (
        f'<!--seo--><meta name="description" content="{d}"><link rel="canonical" href="{url}">'
        f'<meta property="og:type" content="{tur}"><meta property="og:site_name" content="Local Radar"><meta property="og:locale" content="tr_TR">'
        f'<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}">'
        f'<meta name="twitter:card" content="summary"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><!--/seo-->'
    )


def _rehber_seo_uret(dosya_adi, baslik, kisa_ad, temiz_veri):
    url = f"{SITE_TABAN_URL}rehberler/{dosya_adi}"
    if dosya_adi.endswith("-Tum-Ilceler.html"):
        aciklama = f"{kisa_ad} genelinde en çok beğenilen restoran, kafe ve lokantalar; Google puanı, yorum sayısı ve ilçeye göre sıralı rehber."
    else:
        aciklama = f"{kisa_ad} ilçesinde en çok beğenilen restoran, kafe ve lokantalar; Google puanı ve yorum sayısına göre sıralı rehber."
    seo = _seo_blok(url, baslik, aciklama)
    adaylar = [x for x in temiz_veri.get("I", []) if not x.get("u")]
    adaylar.sort(key=lambda x: -(x.get("s") or 0))
    ilk10 = adaylar[:10]
    if not ilk10:
        return seo
    ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": f"{kisa_ad} · Local Radar",
        "url": url,
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": x["n"]}
            for i, x in enumerate(ilk10)
        ],
    }
    return seo + '<!--ld--><script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script><!--/ld-->"


def _populer_seo_uret(cikis_dosya, il_adi):
    ilde = _ek_de(il_adi)
    baslik = f"{ilde} ne yenir, nerede yenir? · Local Radar"
    kisa = f"{ilde} ne yenir, nerede yenir?"
    aciklama = f"{kisa} için en popüler yerler ve yenilecek lezzetler: Google puanı ve yorum sayısına göre sıralı Local Radar listesi."
    return _seo_blok(f"{SITE_TABAN_URL}populer/{cikis_dosya}", baslik, aciklama)


def rehber_html_uret(
    veri, baslik, tarih=None, seo="", sablon_klasoru=SABLON_KLASOR,
    seo_dosya_adi=None, kisa_ad=None, il_adi=None, populer_dosya=None,
):
    """Veri sözlüğünden (`{"O": ..., "I": [...]}`) `templates/rehber.html` ile temiz HTML üretir."""
    temiz = _veri_temizle(veri)
    tarih = tarih or time.strftime("%d.%m.%Y")
    if not seo and seo_dosya_adi:
        ad_kullan = kisa_ad or str(baslik).split("·")[0].strip()
        seo = _rehber_seo_uret(seo_dosya_adi, str(baslik), ad_kullan, temiz)
    il_link = (
        f'<a class="back" href="../il.html?il={quote(str(il_adi))}">← {html.escape(str(il_adi))}</a>'
        if il_adi else ""
    )
    veri_json = json.dumps(temiz, ensure_ascii=False).replace("</", "<\\/")
    return (
        _sablon_oku("rehber.html", sablon_klasoru)
        .replace("__BASLIK__", html.escape(str(baslik)))
        .replace("__SEO__", seo or "")
        .replace("__IL_LINK__", il_link)
        .replace("__POPULER_BANNER__", _populer_banner_html(populer_dosya))
        .replace("__TARIH__", html.escape(str(tarih)))
        .replace("__DATA__", veri_json)
    )


def populer_ilce_uygun_mu(v_dict, dosya_adi):
    """İlçe rehberi 'Neler yenir?' sayfası için uygun mu?"""
    if dosya_adi.replace(".html", "").split("_")[-1].split("-")[-1] in POPULER_ILCE_ZORUNLU:
        return True
    ogeler = v_dict.get("I", [])
    linkli = sum(1 for x in ogeler if isinstance(x.get("l"), str) and x["l"].startswith("http"))
    if linkli >= POPULER_ILCE_MIN_MEKAN:
        return True
    n = 0
    for x in ogeler:
        try:
            if not x.get("u") and float(str(x.get("p", "0")).replace(",", ".")) >= 4.0 and (x.get("y") or 0) >= POPULER_ILCE_YORUM:
                n += 1
        except ValueError:
            pass
    return n >= POPULER_ILCE_MIN_POPULER


def populer_html_uret(veri, dosya_adi, ad=None, ust=None, tarih=None, seo="", sablon_klasoru=SABLON_KLASOR):
    """Veri sözlüğünden `templates/populer.html` ile 'Neler yenir?' sayfası üretir."""
    il = ad or veri.get("il") or dosya_adi.replace("-Tum-Ilceler", "").replace(".html", "").replace("-", " ")
    hepsi = []
    for raw in veri.get("I", []):
        if raw.get("S") not in POPULER_KATEGORILER or raw.get("u") or not raw.get("l"):
            continue
        x = dict(raw)
        try:
            x["_p"] = float(str(x.get("p", "0")).replace(",", "."))
        except ValueError:
            continue
        x["n"] = C._PUA.sub("", x.get("n") or "").strip()
        x["t"] = C._PUA.sub("", x.get("t") or "").strip()
        hepsi.append(x)
    iyi40 = sum(1 for x in hepsi if x["_p"] >= POPULER_MIN_PUAN)
    taban = POPULER_MIN_PUAN if iyi40 >= 12 else 3.8
    kayit = [x for x in hepsi if x["_p"] >= taban]
    dusuk = sorted([x for x in hepsi if x["_p"] < taban], key=lambda x: -(x.get("y") or 0))
    if len(kayit) < 5:
        return None
    mx = max(x.get("y") or 1 for x in kayit)
    esik = max(30, round(mx * 0.08))
    c_ort = sum(x["_p"] for x in kayit) / len(kayit)
    mm = max(20, min(250, round(mx * 0.05)))

    def skor(x):
        v = x.get("y") or 0
        rb = (v * x["_p"] + mm * c_ort) / (v + mm)
        return rb * math.log(v + 10)

    for x in hepsi:
        x["_z"] = C._zincir_mi(x["n"])
    kayit.sort(key=lambda x: (x["_z"], -skor(x)))
    e = lambda t: html.escape(str(t or ""), quote=True)

    def etiketler(x):
        a = C.fold(f"{x['n']} {x['t']}")
        bulunan = [etiket for k, etiket in _LEZZET if k in a][:3]
        return "".join(f"<s>{e(t)}</s>" for t in bulunan)

    def kart(x, sira):
        y = x.get("y") or 0
        gen = 100 if mx <= 100 else max(8, min(100, round(100 * math.log(max(y, 100) / 100) / math.log(mx / 100))))
        rozet = " 💎" if x["_p"] >= 4.7 else ""
        zin = '<s class="z">Ulusal zincir</s>' if x["_z"] else ""
        return (
            f'<a class="k" href="{e(x["l"])}" target="_blank" rel="noopener">'
            f'<span class="no">{sira}</span><span class="g"><b>{e(x["n"])}</b>'
            f'<small>{e(x.get("t"))}</small><span class="et">{zin}{etiketler(x)}</span><i style="width:{gen}%"></i></span>'
            f'<span class="r"><em>⭐ {e(x["p"])}{rozet}</em><u>{y:,} yorum</u></span></a>'
        ).replace(",", ".")

    nitelikli = sum(1 for x in kayit if (x.get("y") or 0) >= esik and not x["_z"])
    boyut = 12 if nitelikli >= 40 else (8 if nitelikli >= 20 else 6)
    efsane, sayac, marka_s = [], {}, {}
    for x in sorted((x for x in kayit if not x["_z"]), key=lambda x: -skor(x)):
        if len(efsane) >= boyut:
            break
        mk = C._populer_anahtar(x.get("n"))
        if sayac.get(x["S"], 0) >= 4 or marka_s.get(mk, 0) >= 2:
            continue
        sayac[x["S"]] = sayac.get(x["S"], 0) + 1
        marka_s[mk] = marka_s.get(mk, 0) + 1
        efsane.append(x)
    devam = []
    if boyut == 12:
        secildi = {id(x) for x in efsane}
        sayac2, marka2 = dict(sayac), dict(marka_s)
        for x in sorted((x for x in kayit if not x["_z"]), key=lambda x: -skor(x)):
            if len(devam) >= 18:
                break
            mk = C._populer_anahtar(x.get("n"))
            if id(x) in secildi or sayac2.get(x["S"], 0) >= 8 or marka2.get(mk, 0) >= 2:
                continue
            sayac2[x["S"]] = sayac2.get(x["S"], 0) + 1
            marka2[mk] = marka2.get(mk, 0) + 1
            devam.append(x)
    devam_html = ""
    if len(devam) >= 3:
        devam_html = (
            f'<details class="dev"><summary>▼ Devamını göster ({len(efsane) + 1}–{len(efsane) + len(devam)})</summary>'
            + "".join(kart(x, len(efsane) + n + 1) for n, x in enumerate(devam))
            + "</details>"
        )
    bol = [(
        "kacirma", "🔥 Kaçırma",
        f'<section id="kacirma"><h2>🔥 Şehrin klasikleri: en çok konuşulan {len(efsane)} mekan</h2>'
        + "".join(kart(x, n + 1) for n, x in enumerate(efsane)) + devam_html + "</section>",
    )]
    for sn, kat in enumerate(POPULER_KATEGORILER):
        tum = [x for x in kayit if x["S"] == kat]
        if not tum:
            continue
        kmax = max(x.get("y") or 0 for x in tum)
        ke = max(min(esik, round(kmax * 0.30)), min(100, esik))
        ic = [x for x in tum if (x.get("y") or 0) >= ke][:20]
        if len(ic) >= 2:
            sid = f"k{sn}"
            bol.append((
                sid, POPULER_KISA.get(kat, kat),
                f'<section id="{sid}"><h2>{e(kat)}</h2>'
                + "".join(kart(x, n + 1) for n, x in enumerate(ic)) + "</section>",
            ))
    dl = dusuk[:8]
    tb = str(taban).replace(".", ",")
    tek = "4,0'ın" if taban == 4.0 else "3,8'in"
    if len(dl) >= 2:
        bol.append((
            "dusuk", "⚠️ Puanı düşük",
            f'<section id="dusuk"><h2>⚠️ Çok popüler ama puanı {tek} altında</h2>'
            '<p class="not">Yorum sayısı yüksek, fakat memnuniyet puanı düşük kalan meşhur duraklar. Gitmeden önce güncel yorumlara göz atmanda fayda var.</p>'
            + "".join(kart(x, n + 1) for n, x in enumerate(dl)) + "</section>",
        ))
    tarih = tarih or time.strftime("%d.%m.%Y")
    ilde = _ek_de(il)
    ile = _ek_e(il)
    il_hedef = ust or il
    il_link = f'<a class="geri" href="../il.html?il={quote(str(il_hedef))}">← {e(il_hedef)}</a>' if il_hedef else ""
    cipler = "".join(f'<a href="#{sid}">{e(etiket)}</a>' for sid, etiket, _ in bol)
    govde = "".join(b for _, _, b in bol)
    return (
        _sablon_oku("populer.html", sablon_klasoru)
        .replace("__ILDE__", e(ilde))
        .replace("__ILE__", e(ile))
        .replace("__IL__", e(il))
        .replace("__IL_LINK__", il_link)
        .replace("__UST_ON__", e(ust + " · " if ust else ""))
        .replace("__REHBER__", e(dosya_adi))
        .replace("__TB__", tb)
        .replace("__TARIH__", e(tarih))
        .replace("__CIPLER__", cipler)
        .replace("__GOVDE__", govde)
        .replace("__SEO__", seo or "")
    )


def _il_dosyalarini_bul(il_klasoru=DATA_IL_KLASOR, secili_il=None):
    dosyalar = sorted(glob.glob(os.path.join(il_klasoru, "*.json")))
    if not secili_il:
        return dosyalar
    aranan = slug_temiz(secili_il).lower()
    return [
        p for p in dosyalar
        if os.path.splitext(os.path.basename(p))[0].lower() == aranan
    ]


def derle(
    il_klasoru=DATA_IL_KLASOR,
    hedef_kok=REPO_KOK,
    secili_il=None,
    rehber_uret_aktif=True,
    populer_uret_aktif=True,
    indeks_guncelle=False,
    sablon_klasoru=SABLON_KLASOR,
):
    """`data/iller/*.json` dosyalarından rehberleri ve 'Neler yenir?' sayfalarını derler."""
    rehber_hedef = os.path.join(hedef_kok, "rehberler")
    populer_hedef = os.path.join(hedef_kok, "populer")
    if rehber_uret_aktif:
        os.makedirs(rehber_hedef, exist_ok=True)
    if populer_uret_aktif:
        os.makedirs(populer_hedef, exist_ok=True)

    json_dosyalar = _il_dosyalarini_bul(il_klasoru, secili_il=secili_il)
    if not json_dosyalar:
        raise FileNotFoundError(f"İl JSON dosyası bulunamadı ({il_klasoru}, filtre={secili_il!r})")

    # Şablonları önceden önbelleğe al (iş parçacığı güvenli okuma)
    if rehber_uret_aktif:
        _sablon_oku("rehber.html", sablon_klasoru)
    if populer_uret_aktif:
        _sablon_oku("populer.html", sablon_klasoru)

    il_verileri = []
    for yol in json_dosyalar:
        with open(yol, encoding="utf-8") as fh:
            il_verileri.append(json.load(fh))

    # Önce hangi rehberlerin 'Neler yenir?' sayfası olacağını hesapla (sıçramasız gömülü banner için)
    populer_harita = {}  # rehber_dosya_adi -> populer_dosya_adi
    il_pop_adlar = set()
    for d in il_verileri:
        slug = d.get("slug") or ""
        tum_dosya = f"{slug}-Tum-Ilceler.html"
        _, v_tum = il_rehber_coz(d, tum_dosya)
        if v_tum is not None:
            cikis = f"{slug}.html"
            populer_harita[tum_dosya] = cikis
            il_pop_adlar.add(cikis)
    for d in il_verileri:
        for dosya_adi, meta in (d.get("rehberler") or {}).items():
            if meta.get("tur") != "ilce" or dosya_adi in il_pop_adlar:
                continue
            _, v_ilce = il_rehber_coz(d, dosya_adi)
            if v_ilce is not None and populer_ilce_uygun_mu(v_ilce, dosya_adi):
                populer_harita[dosya_adi] = dosya_adi

    rehber_say = 0
    if rehber_uret_aktif:
        is_listesi = []
        for d in il_verileri:
            slug = d.get("slug") or ""
            il_adi = il_adi_duzelt(d.get("il") or slug, slug)
            rehberler = d.get("rehberler") or {}
            if rehberler:
                for dosya_adi in rehberler:
                    meta, v_dict = il_rehber_coz(d, dosya_adi)
                    if v_dict is not None:
                        is_listesi.append((dosya_adi, il_adi, meta, v_dict))
            else:
                dosya_adi = f"{slug}-Tum-Ilceler.html"
                meta, v_dict = il_rehber_coz(d, dosya_adi)
                if v_dict is not None:
                    is_listesi.append((dosya_adi, il_adi, meta, v_dict))

        def _yaz_rehber(gorev):
            dosya_adi, il_adi, meta, v_dict = gorev
            baslik = meta.get("baslik") or meta.get("ad") or dosya_adi[:-5]
            icerik = rehber_html_uret(
                v_dict,
                baslik=baslik,
                tarih=meta.get("guncelleme") or "",
                sablon_klasoru=sablon_klasoru,
                seo_dosya_adi=dosya_adi,
                kisa_ad=meta.get("ad") or baslik.split("·")[0].strip(),
                il_adi=il_adi,
                populer_dosya=populer_harita.get(dosya_adi),
            )
            guvenli_yaz(os.path.join(rehber_hedef, dosya_adi), icerik)
            return 1

        with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as havuz:
            rehber_say = sum(havuz.map(_yaz_rehber, is_listesi))

        if not secili_il:
            gecerli_rehber = {g[0] for g in is_listesi}
            for eski_ad in os.listdir(rehber_hedef):
                if eski_ad.lower().endswith(".html") and eski_ad not in gecerli_rehber:
                    os.remove(os.path.join(rehber_hedef, eski_ad))

    il_pop_say = 0
    ilce_pop_say = 0
    pop_liste = []

    if populer_uret_aktif:
        yazilan_adlar = set()
        # 1) İl sayfaları
        for d in il_verileri:
            slug = d.get("slug") or ""
            il_adi = il_adi_duzelt(d.get("il") or slug, slug)
            tum_dosya = f"{slug}-Tum-Ilceler.html"
            meta, v_dict = il_rehber_coz(d, tum_dosya)
            if v_dict is None:
                continue
            cikis = f"{slug}.html"
            cikti = populer_html_uret(
                v_dict,
                tum_dosya,
                ad=il_adi,
                tarih=(meta or {}).get("guncelleme") or d.get("guncelleme"),
                seo=_populer_seo_uret(cikis, il_adi),
                sablon_klasoru=sablon_klasoru,
            )
            if cikti:
                guvenli_yaz(os.path.join(populer_hedef, cikis), cikti)
                pop_liste.append(tum_dosya)
                yazilan_adlar.add(cikis)
                il_pop_say += 1

        # 2) Uygun büyük / turistik ilçe sayfaları
        ilce_adaylar = []
        for d in il_verileri:
            slug = d.get("slug") or ""
            il_adi = il_adi_duzelt(d.get("il") or slug, slug)
            for dosya_adi, meta in (d.get("rehberler") or {}).items():
                if meta.get("tur") != "ilce" or dosya_adi in yazilan_adlar:
                    continue
                ilce_adaylar.append((dosya_adi, il_adi, d))

        ilce_adaylar.sort(key=lambda t: t[0].lower())
        for dosya_adi, il_adi, d in ilce_adaylar:
            meta, v_dict = il_rehber_coz(d, dosya_adi)
            if v_dict is None or not populer_ilce_uygun_mu(v_dict, dosya_adi):
                continue
            ilce_adi = meta.get("ilce") or meta.get("ad") or dosya_adi[:-5]
            cikti = populer_html_uret(
                v_dict,
                dosya_adi,
                ad=ilce_adi,
                ust=il_adi,
                tarih=meta.get("guncelleme") or d.get("guncelleme"),
                seo=_populer_seo_uret(dosya_adi, ilce_adi),
                sablon_klasoru=sablon_klasoru,
            )
            if cikti:
                guvenli_yaz(os.path.join(populer_hedef, dosya_adi), cikti)
                pop_liste.append(dosya_adi)
                ilce_pop_say += 1

        if not secili_il:
            gecerli_pop = {x.replace("-Tum-Ilceler", "") for x in pop_liste}
            for eski_ad in os.listdir(populer_hedef):
                if eski_ad.lower().endswith(".html") and eski_ad not in gecerli_pop:
                    os.remove(os.path.join(populer_hedef, eski_ad))
            guvenli_json_yaz(os.path.join(hedef_kok, "populer.json"), pop_liste)

    if indeks_guncelle and not secili_il:
        _, _, ozet = veri_cikar.indeks_jsonlardan_uret(
            il_klasoru=il_klasoru,
            indeks_guncelle=(os.path.abspath(hedef_kok) == os.path.abspath(REPO_KOK)),
        )
        if os.path.abspath(hedef_kok) != os.path.abspath(REPO_KOK):
            dosyalar = sorted(ozet, key=str.lower)
            guvenli_json_yaz(os.path.join(hedef_kok, "rehberler.json"), dosyalar, indent=2)
            guvenli_json_yaz(os.path.join(hedef_kok, "ozet.json"), ozet)

    return rehber_say, il_pop_say, ilce_pop_say


def main():
    p = argparse.ArgumentParser(description="data/iller/*.json kaynağından HTML rehber ve popüler sayfalarını derler.")
    p.add_argument("--iller", default=DATA_IL_KLASOR, help="İl JSON klasörü")
    p.add_argument("--hedef-kok", default=REPO_KOK, help="Çıktı kök klasörü (varsayılan: LocalRadar kökü)")
    p.add_argument("--il", default=None, help="Yalnızca belirtilen ili derle (örn. Gaziantep)")
    p.add_argument("--sadece-rehber", action="store_true", help="Yalnızca rehberler/*.html üret")
    p.add_argument("--sadece-populer", action="store_true", help="Yalnızca populer/*.html + populer.json üret")
    p.add_argument("--indeks", action="store_true", help="Dizin JSON dosyalarını (rehberler.json, ozet.json) da yenile")
    args = p.parse_args()

    rehber_aktif = not args.sadece_populer
    populer_aktif = not args.sadece_rehber
    t0 = time.time()
    r_say, il_p, ilce_p = derle(
        il_klasoru=args.iller,
        hedef_kok=args.hedef_kok,
        secili_il=args.il,
        rehber_uret_aktif=rehber_aktif,
        populer_uret_aktif=populer_aktif,
        indeks_guncelle=args.indeks,
    )
    sure = time.time() - t0
    parcalar = []
    if rehber_aktif:
        parcalar.append(f"{r_say} rehber HTML")
    if populer_aktif:
        parcalar.append(f"{il_p} il + {ilce_p} ilce 'Neler yenir?' sayfasi")
    print(f"Derleme tamamlandi ({sure:.1f} sn): " + " | ".join(parcalar))


if __name__ == "__main__":
    main()
