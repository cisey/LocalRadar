# -*- coding: utf-8 -*-
"""LocalRadar üretim betikleri için ortak veri katmanı ve filtre yardımcıları.

Tüm `*_uret.py` betikleri HTML'leri tek tek regex ile parse etmek ve
`exec(open('ulusal_uret.py')...)` yapmak yerine bu modülü kullanır.
Öncelikle `data/iller/<Il>.json` katmanından okur; henüz oluşturulmamışsa
`rehberler/*-Tum-Ilceler.html` dosyalarına otomatik geri düşer.
"""
import glob
import json
import os
import re
import sys

REPO_KOK = os.path.dirname(os.path.abspath(__file__))
DATA_KLASOR = os.path.join(REPO_KOK, "data")
DATA_IL_KLASOR = os.path.join(DATA_KLASOR, "iller")
DATA_ILCE_LISTESI = os.path.join(DATA_KLASOR, "ilce_listesi.json")
REHBER_KLASOR = os.path.join(REPO_KOK, "rehberler")


class _YerelCore:
    """local_radar_core bulunamazsa (örn. GitHub Actions) devreye giren eşdeğer yedek."""

    POPULER_KATEGORILER = [
        "Döner & Kebap", "Çiğ Köfte", "Pide & Lahmacun", "Türk & Aile Restoranı",
        "Balık & Deniz Ürünleri", "Kahvaltı", "Fırın & Tatlı", "Kafe & Kahve",
        "Fast food & Burger & Pizza",
    ]
    _PUA = re.compile(r"[\ue000-\uf8ff]")
    _ULUSAL_ZINCIR = (
        "komagene", "mado", "burger king", "mcdonald", "starbucks", "kahve dunyasi",
        "tavuk dunyasi", "domino", "pizza hut", "popeyes", "little caesars", "kfc",
        "subway", "dunkin", "simit sarayi", "baydoner", "arbys", "carls jr", "sbarro",
        "gloria jeans", "caffe nero", "espresso lab", "usta donerci", "kofteci yusuf",
        "pizza pizza", "burger lab",
    )
    _ZINCIR_RE = re.compile(
        r"(?<![a-z0-9])(" + "|".join(re.escape(z) for z in _ULUSAL_ZINCIR) + r")(?![a-z0-9])"
    )

    @staticmethod
    def fold(s):
        s = str(s or "").replace("İ", "i").replace("I", "i").lower()
        return s.translate(str.maketrans("ıçğöşüâîû", "icgosuaiu"))

    @classmethod
    def _populer_anahtar(cls, ad):
        a = cls.fold(ad or "")
        for ayir in (" - ", "-", "(", " | ", ","):
            a = a.split(ayir)[0]
        return re.sub(r"\s+", " ", a).strip()

    @classmethod
    def _zincir_mi(cls, ad):
        return bool(cls._ZINCIR_RE.search(cls.fold(ad or "")))


def _core_yukle():
    adaylar = []
    env_yol = os.environ.get("LOCAL_RADAR_PATH")
    if env_yol:
        adaylar.append(env_yol)
    ust = os.path.dirname(REPO_KOK)
    adaylar.extend([
        ust,
        os.path.join(ust, "local-radar"),
        os.path.join(os.path.dirname(ust), "local-radar"),
    ])
    for d in adaylar:
        if d and os.path.isfile(os.path.join(d, "local_radar_core.py")):
            if d not in sys.path:
                sys.path.insert(0, d)
            try:
                import local_radar_core as _c
                return _c
            except Exception:
                pass
    return _YerelCore


C = _core_yukle()

# ---------- İl adları ve plaka kodları ----------
BUY = {"İstanbul", "Ankara", "İzmir"}
KOTA_BUY, KOTA_DIGER, KOTA_KAT, TOPLAM = 5, 3, 20, 100
MIN_P, MIN_Y, YEDEK_Y = 4.2, 150, 80

DUZ = {
    "Adiyaman": "Adıyaman", "Agri": "Ağrı", "Aydin": "Aydın", "Balikesir": "Balıkesir",
    "Bartin": "Bartın", "Bingol": "Bingöl", "Canakkale": "Çanakkale", "Cankiri": "Çankırı",
    "Corum": "Çorum", "Diyarbakir": "Diyarbakır", "Duzce": "Düzce", "Elazig": "Elazığ",
    "Eskisehir": "Eskişehir", "Gumushane": "Gümüşhane", "Igdir": "Iğdır", "Istanbul": "İstanbul",
    "Izmir": "İzmir", "Kahramanmaras": "Kahramanmaraş", "Karabuk": "Karabük", "Kirikkale": "Kırıkkale",
    "Kirklareli": "Kırklareli", "Kirsehir": "Kırşehir", "Kutahya": "Kütahya", "Mugla": "Muğla",
    "Mus": "Muş", "Nevsehir": "Nevşehir", "Nigde": "Niğde", "Sanliurfa": "Şanlıurfa",
    "Sirnak": "Şırnak", "Tekirdag": "Tekirdağ", "Usak": "Uşak", "Mardin": "Mardin",
    "Antalya": "Antalya", "Afyonkarahisar": "Afyonkarahisar", "Karaman": "Karaman",
    "Kilis": "Kilis", "Osmaniye": "Osmaniye", "Hakkari": "Hakkâri",
}

_ILLER_PLAKA = [
    "Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Amasya", "Ankara", "Antalya", "Artvin",
    "Aydın", "Balıkesir", "Bilecik", "Bingöl", "Bitlis", "Bolu", "Burdur", "Bursa", "Çanakkale",
    "Çankırı", "Çorum", "Denizli", "Diyarbakır", "Edirne", "Elazığ", "Erzincan", "Erzurum",
    "Eskişehir", "Gaziantep", "Giresun", "Gümüşhane", "Hakkâri", "Hatay", "Isparta", "Mersin",
    "İstanbul", "İzmir", "Kars", "Kastamonu", "Kayseri", "Kırklareli", "Kırşehir", "Kocaeli",
    "Konya", "Kütahya", "Malatya", "Manisa", "Kahramanmaraş", "Mardin", "Muğla", "Muş",
    "Nevşehir", "Niğde", "Ordu", "Rize", "Sakarya", "Samsun", "Siirt", "Sinop", "Sivas",
    "Tekirdağ", "Tokat", "Trabzon", "Tunceli", "Şanlıurfa", "Uşak", "Van", "Yozgat",
    "Zonguldak", "Aksaray", "Bayburt", "Karaman", "Kırıkkale", "Batman", "Şırnak", "Bartın",
    "Ardahan", "Iğdır", "Yalova", "Karabük", "Kilis", "Osmaniye", "Düzce",
]
PLAKA = {C.fold(n): "{:02d}".format(i + 1) for i, n in enumerate(_ILLER_PLAKA)}

# ---------- Filtre ve metin temizleme kuralları ----------
KARA_AD = re.compile(
    r"(?<![a-z])(bungalov|glamping|truzim|oksijen|allahuekber|din\W*tes|tahin|armada|kentpark|"
    r"cepa|panora|ankamall|pazari|cicekci|cicekcilik|hediyelik|rafting|binicilik|termal|"
    r"dinlenme|petrol|akaryakit|avm|otel|oteli|hotel)(?![a-z])"
)
KARA_TUR = re.compile(
    r"bayi|bakkal|peynirci|alisveris|oyun salonu|kamp|nargile|dugun|otel|pansiyon|konaklama|"
    r"termal|hediyelik|cicek|rafting|binicilik|turizm|market|tesis|bungalow|plaj|havuz|"
    r"lounge bar|gece kulubu"
)
YEMEK_TUR = re.compile(
    r"restoran|lokanta|kebap|pide|kafe|cafe|kahvalti|firin|pastane|tatli|balik|kofte|"
    r"et yemek|corba|kafeterya"
)
ALKOL = re.compile(
    r"(?<![a-z])bar(?![a-z])|(restaurant|restoran|cafe|kafe|lounge|gastro|pub)\s*(&|ve)?\s*bar(?![a-z])|"
    r"(?<![a-z])(meyhane|meyhanesi|pub|birahane|biraci|taverna|tavern|brewery|brewhouse|"
    r"cocktails?|kokteyl(?:ler)?|wine|sarap|sarapci|rakici|gece kulubu|nightclub|night club)(?![a-z])"
)
HARIC = re.compile(r"(?<![a-z])(gezi evi|nostalji gezi)(?![a-z])")
ZINCIR_EK = re.compile(r"(?<![a-z])(oses|cigkoftem|espressolab|burger yiyelim)(?![a-z])")
GEN = set(
    "restaurant restoran lokantasi lokanta kebap kebab cafe kafe sirkeci sultanahmet "
    "pide salonu evi ocakbasi usta ustanin yeri".split()
)

USTA_GR = [
    (k, re.compile("(?<![a-z])(?:" + v + ")"))
    for k, v in [
        ("Çorba", r"corba|iskembe|paca"),
        ("Ciğer", r"ciger"),
        ("Tantuni", r"tantuni"),
        ("Kokoreç", r"kokorec"),
        ("Katmer", r"katmer"),
        ("Künefe", r"kunefe"),
        ("Baklava", r"baklava"),
        ("Lahmacun", r"lahmacun"),
        ("Mantı", r"manti"),
        ("Börek", r"borek"),
        ("Köfte", r"kofte|kofteci"),
        ("Pide", r"pide|pideci"),
        ("Kebap", r"kebap|kebab|ocakbasi"),
        ("Döner", r"doner"),
        ("Balık", r"balik(?!ligol)"),
        ("Kahvaltı", r"kahvalti"),
        ("Dondurma", r"dondurma"),
        ("Tavuk", r"tavuk|pilic"),
        ("Kumpir & Waffle", r"kumpir|waffle"),
        ("Simit & Poğaça", r"simit|pogaca"),
    ]
]
USTA_DIGER = re.compile(r"gozleme|ev yemek|anne yemek|makarna|(?<![a-z])tost(?![a-z])|tahin")


def kara(n, t):
    fa = C.fold(n)
    ft = C.fold(t)
    if HARIC.search(fa):
        return True
    if KARA_AD.search(fa) or ALKOL.search(fa) or ZINCIR_EK.search(fa):
        return True
    return bool(KARA_TUR.search(ft)) and not YEMEK_TUR.search(ft)


def temiz(n):
    n = re.split(r"\s*[|\[(]\s*", n)[0]
    m = re.split(r"\s+[-–]\s+", n)
    if len(m) > 1 and len(m[0]) >= 3:
        n = m[0]
    if len(n) > 30 and "," in n:
        n = n.split(",")[0]
    return n.replace("_", " ").strip(" ,-")


def marka(n):
    w = [x for x in re.split(r"[^a-z0-9]+", C._populer_anahtar(n)) if x and x not in GEN]
    return " ".join(w[:2]) or C._populer_anahtar(n)


def il_adi_duzelt(ham_ad, il_slug):
    return DUZ.get(ham_ad, DUZ.get(il_slug, ham_ad or il_slug))


# ---------- Güvenli (atomik) dosya yazma ----------
def guvenli_yaz(yol, icerik):
    dizin = os.path.dirname(os.path.abspath(yol))
    if dizin:
        os.makedirs(dizin, exist_ok=True)
    tmp = yol + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(icerik)
    os.replace(tmp, yol)


def guvenli_json_yaz(yol, veri, indent=None):
    if indent is None:
        metin = json.dumps(veri, ensure_ascii=False, separators=(",", ":"))
    else:
        metin = json.dumps(veri, ensure_ascii=False, indent=indent)
    guvenli_yaz(yol, metin)


# ---------- JSON veri katmanı okuyucuları ----------
def html_const_v_oku(yol):
    """Tek bir rehber HTML dosyasından (baslik_ad, V_dict) döner."""
    with open(yol, encoding="utf-8") as f:
        h = f.read()
    i = h.find("const V=")
    if i < 0:
        return None, None
    v = json.JSONDecoder().raw_decode(h[i + 8:])[0]
    m = re.search(r"<title>([^<·–-]+)", h)
    ad = m.group(1).strip() if m else os.path.splitext(os.path.basename(yol))[0]
    return ad, v


def illeri_oku(il_klasoru=None, rehber_klasoru=None):
    """81 il verisini sırayla (il_slug, il_adi, v_dict) olarak üretir.

    Önce `data/iller/*.json` dosyalarını okur. Klasör yoksa/boşsa
    `rehberler/*-Tum-Ilceler.html` dosyalarına geri düşer.
    """
    il_dir = il_klasoru or DATA_IL_KLASOR
    json_dosyalar = sorted(glob.glob(os.path.join(il_dir, "*.json")))
    if json_dosyalar:
        for yol in json_dosyalar:
            with open(yol, encoding="utf-8") as f:
                d = json.load(f)
            slug = d.get("slug") or os.path.splitext(os.path.basename(yol))[0]
            il_adi = il_adi_duzelt(d.get("il") or slug, slug)
            yield slug, il_adi, {"O": d.get("O", {}), "I": d.get("I", [])}
        return

    r_dir = rehber_klasoru or REHBER_KLASOR
    for yol in sorted(glob.glob(os.path.join(r_dir, "*-Tum-Ilceler.html"))):
        slug = os.path.basename(yol).replace("-Tum-Ilceler.html", "")
        ham_ad, v = html_const_v_oku(yol)
        if v is None:
            continue
        yield slug, il_adi_duzelt(ham_ad, slug), v


def temiz_satirlari_yukle(il_klasoru=None):
    """ulusal_uret.py ve gizli_uret.py için temizlenmiş satır listesini döndürür."""
    rows = []
    ilmax = {}
    ad = {}
    elenen = []
    for il, il_adi, v in illeri_oku(il_klasoru=il_klasoru):
        ad[il] = il_adi
        L = []
        for x in v.get("I", []):
            if x.get("S") not in C.POPULER_KATEGORILER or x.get("u") or not x.get("l"):
                continue
            try:
                p = float(str(x["p"]).replace(",", "."))
            except Exception:
                continue
            n0 = C._PUA.sub("", x.get("n") or "").strip()
            t = C._PUA.sub("", x.get("t") or "")
            y = x.get("y") or 0
            if not (0 < p <= 5) or C._zincir_mi(n0) or re.search(r"dinlenme|petrol|avm|otel", C.fold(n0 + " " + t)):
                continue
            if kara(n0, t):
                if p >= MIN_P and y >= MIN_Y:
                    elenen.append("%s | %s | %s | %s yorum | %s" % (n0, il_adi, t, y, p))
                continue
            L.append(dict(
                il=il, n=temiz(n0), p=p, y=y, S=x["S"], c=x.get("c") or "",
                k=marka(n0), l=x["l"], e=x.get("e"), b=x.get("b"),
            ))
        if L:
            ys = sorted((a["y"] for a in L), reverse=True)
            ilmax[il] = ys[1] if len(ys) > 1 and ys[0] > 3 * ys[1] else ys[0]
            rows += L
    return rows, ilmax, ad, elenen


def gtag_oku():
    """puanlama.html içinde Google tag varsa onu, yoksa boş string döner."""
    yol = os.path.join(REPO_KOK, "puanlama.html")
    if not os.path.exists(yol):
        return ""
    with open(yol, encoding="utf-8") as f:
        t = f.read()
    i = t.find("<!-- Google tag")
    j = t.find("<meta charset")
    return t[i:j] if (0 <= i < j) else ""
