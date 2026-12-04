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

IL_ILCE = {
    "Adana": ["Aladağ", "Ceyhan", "Çukurova", "Feke", "İmamoğlu", "Karaisalı", "Karataş", "Kozan", "Pozantı", "Saimbeyli", "Sarıçam", "Seyhan", "Tufanbeyli", "Yumurtalık", "Yüreğir"],
    "Adıyaman": ["Besni", "Çelikhan", "Gerger", "Gölbaşı", "Kahta", "Merkez", "Samsat", "Sincik", "Tut"],
    "Afyonkarahisar": ["Başmakçı", "Bayat", "Bolvadin", "Çay", "Çobanlar", "Dazkırı", "Dinar", "Emirdağ", "Evciler", "Hocalar", "İhsaniye", "İscehisar", "Kızılören", "Merkez", "Sandıklı", "Sinanpaşa", "Sultandağı", "Şuhut"],
    "Ağrı": ["Diyadin", "Doğubayazıt", "Eleşkirt", "Hamur", "Merkez", "Patnos", "Taşlıçay", "Tutak"],
    "Aksaray": ["Ağaçören", "Eskil", "Gülağaç", "Güzelyurt", "Merkez", "Ortaköy", "Sarıyahşi", "Sultanhanı"],
    "Amasya": ["Göynücek", "Gümüşhacıköy", "Hamamözü", "Merkez", "Merzifon", "Suluova", "Taşova"],
    "Ankara": ["Akyurt", "Altındağ", "Ayaş", "Bala", "Beypazarı", "Çamlıdere", "Çankaya", "Çubuk", "Elmadağ", "Etimesgut", "Evren", "Gölbaşı", "Güdül", "Haymana", "Kahramankazan", "Kalecik", "Keçiören", "Kızılcahamam", "Mamak", "Nallıhan", "Polatlı", "Pursaklar", "Sincan", "Şereflikoçhisar", "Yenimahalle"],
    "Antalya": ["Akseki", "Aksu", "Alanya", "Demre", "Döşemealtı", "Elmalı", "Finike", "Gazipaşa", "Gündoğmuş", "İbradı", "Kaş", "Kemer", "Kepez", "Konyaaltı", "Korkuteli", "Kumluca", "Manavgat", "Muratpaşa", "Serik"],
    "Ardahan": ["Çıldır", "Damal", "Göle", "Hanak", "Merkez", "Posof"],
    "Artvin": ["Ardanuç", "Arhavi", "Borçka", "Hopa", "Kemalpaşa", "Merkez", "Murgul", "Şavşat", "Yusufeli"],
    "Aydın": ["Bozdoğan", "Buharkent", "Çine", "Didim", "Efeler", "Germencik", "İncirliova", "Karacasu", "Karpuzlu", "Koçarlı", "Köşk", "Kuşadası", "Kuyucak", "Nazilli", "Söke", "Sultanhisar", "Yenipazar"],
    "Balıkesir": ["Altıeylül", "Ayvalık", "Balya", "Bandırma", "Bigadiç", "Burhaniye", "Dursunbey", "Edremit", "Erdek", "Gömeç", "Gönen", "Havran", "İvrindi", "Karesi", "Kepsut", "Manyas", "Marmara", "Savaştepe", "Sındırgı", "Susurluk"],
    "Bartın": ["Amasra", "Kurucaşile", "Merkez", "Ulus"],
    "Batman": ["Beşiri", "Gercüş", "Hasankeyf", "Kozluk", "Merkez", "Sason"],
    "Bayburt": ["Aydıntepe", "Demirözü", "Merkez"],
    "Bilecik": ["Bozüyük", "Gölpazarı", "İnhisar", "Merkez", "Osmaneli", "Pazaryeri", "Söğüt", "Yenipazar"],
    "Bingöl": ["Adaklı", "Genç", "Karlıova", "Kiğı", "Merkez", "Solhan", "Yayladere", "Yedisu"],
    "Bitlis": ["Adilcevaz", "Ahlat", "Güroymak", "Hizan", "Merkez", "Mutki", "Tatvan"],
    "Bolu": ["Dörtdivan", "Gerede", "Göynük", "Kıbrıscık", "Mengen", "Merkez", "Mudurnu", "Seben", "Yeniçağa"],
    "Burdur": ["Ağlasun", "Altınyayla", "Bucak", "Çavdır", "Çeltikçi", "Gölhisar", "Karamanlı", "Kemer", "Merkez", "Tefenni", "Yeşilova"],
    "Bursa": ["Büyükorhan", "Gemlik", "Gürsu", "Harmancık", "İnegöl", "İznik", "Karacabey", "Keles", "Kestel", "Mudanya", "Mustafakemalpaşa", "Nilüfer", "Orhaneli", "Orhangazi", "Osmangazi", "Yenişehir", "Yıldırım"],
    "Çanakkale": ["Ayvacık", "Bayramiç", "Biga", "Bozcaada", "Çan", "Eceabat", "Ezine", "Gelibolu", "Gökçeada", "Lapseki", "Merkez", "Yenice"],
    "Çankırı": ["Atkaracalar", "Bayramören", "Çerkeş", "Eldivan", "Ilgaz", "Kızılırmak", "Korgun", "Kurşunlu", "Merkez", "Orta", "Şabanözü", "Yapraklı"],
    "Çorum": ["Alaca", "Bayat", "Boğazkale", "Dodurga", "İskilip", "Kargı", "Laçin", "Mecitözü", "Merkez", "Oğuzlar", "Ortaköy", "Osmancık", "Sungurlu", "Uğurludağ"],
    "Denizli": ["Acıpayam", "Babadağ", "Baklan", "Bekilli", "Beyağaç", "Bozkurt", "Buldan", "Çal", "Çameli", "Çardak", "Çivril", "Güney", "Honaz", "Kale", "Merkezefendi", "Pamukkale", "Sarayköy", "Serinhisar", "Tavas"],
    "Diyarbakır": ["Bağlar", "Bismil", "Çermik", "Çınar", "Çüngüş", "Dicle", "Eğil", "Ergani", "Hani", "Hazro", "Kayapınar", "Kocaköy", "Kulp", "Lice", "Silvan", "Sur", "Yenişehir"],
    "Düzce": ["Akçakoca", "Cumayeri", "Çilimli", "Gölyaka", "Gümüşova", "Kaynaşlı", "Merkez", "Yığılca"],
    "Edirne": ["Enez", "Havsa", "İpsala", "Keşan", "Lalapaşa", "Meriç", "Merkez", "Süloğlu", "Uzunköprü"],
    "Elazığ": ["Ağın", "Alacakaya", "Arıcak", "Baskil", "Harput", "Karakoçan", "Keban", "Kovancılar", "Maden", "Merkez", "Palu", "Sivrice"],
    "Erzincan": ["Çayırlı", "İliç", "Kemah", "Kemaliye", "Merkez", "Otlukbeli", "Refahiye", "Tercan", "Üzümlü"],
    "Erzurum": ["Aşkale", "Aziziye", "Çat", "Hınıs", "Horasan", "İspir", "Karaçoban", "Karayazı", "Köprüköy", "Narman", "Oltu", "Olur", "Palandöken", "Pasinler", "Pazaryolu", "Şenkaya", "Tekman", "Tortum", "Uzundere", "Yakutiye"],
    "Eskişehir": ["Alpu", "Beylikova", "Çifteler", "Günyüzü", "Han", "İnönü", "Mahmudiye", "Mihalgazi", "Mihalıççık", "Odunpazarı", "Sarıcakaya", "Seyitgazi", "Sivrihisar", "Tepebaşı"],
    "Gaziantep": ["Araban", "İslahiye", "Karkamış", "Nizip", "Nurdağı", "Oğuzeli", "Şahinbey", "Şehitkamil", "Yavuzeli"],
    "Giresun": ["Alucra", "Bulancak", "Çamoluk", "Çanakçı", "Dereli", "Doğankent", "Espiye", "Eynesil", "Görele", "Güce", "Keşap", "Merkez", "Piraziz", "Şebinkarahisar", "Tirebolu", "Yağlıdere"],
    "Gümüşhane": ["Kelkit", "Köse", "Kürtün", "Merkez", "Şiran", "Torul"],
    "Hakkâri": ["Çukurca", "Derecik", "Merkez", "Şemdinli", "Yüksekova"],
    "Hatay": ["Altınözü", "Antakya", "Arsuz", "Belen", "Defne", "Dörtyol", "Erzin", "Hassa", "İskenderun", "Kırıkhan", "Kumlu", "Payas", "Reyhanlı", "Samandağ", "Yayladağı"],
    "Iğdır": ["Aralık", "Karakoyunlu", "Merkez", "Tuzluca"],
    "Isparta": ["Aksu", "Atabey", "Eğirdir", "Gelendost", "Gönen", "Keçiborlu", "Merkez", "Senirkent", "Sütçüler", "Şarkikaraağaç", "Uluborlu", "Yalvaç", "Yenişarbademli"],
    "İstanbul": ["Adalar", "Arnavutköy", "Ataşehir", "Avcılar", "Bağcılar", "Bahçelievler", "Bakırköy", "Başakşehir", "Bayrampaşa", "Beşiktaş", "Beykoz", "Beylikdüzü", "Beyoğlu", "Büyükçekmece", "Çatalca", "Çekmeköy", "Esenler", "Esenyurt", "Eyüpsultan", "Fatih", "Gaziosmanpaşa", "Güngören", "Kadıköy", "Kağıthane", "Kartal", "Küçükçekmece", "Maltepe", "Pendik", "Sancaktepe", "Sarıyer", "Silivri", "Sultanbeyli", "Sultangazi", "Şile", "Şişli", "Tuzla", "Ümraniye", "Üsküdar", "Zeytinburnu"],
    "İzmir": ["Aliağa", "Balçova", "Bayındır", "Bayraklı", "Bergama", "Beydağ", "Bornova", "Buca", "Çeşme", "Çiğli", "Dikili", "Foça", "Gaziemir", "Güzelbahçe", "Karabağlar", "Karaburun", "Karşıyaka", "Kemalpaşa", "Kınık", "Kiraz", "Konak", "Menderes", "Menemen", "Narlıdere", "Ödemiş", "Seferihisar", "Selçuk", "Tire", "Torbalı", "Urla"],
    "Kahramanmaraş": ["Afşin", "Andırın", "Çağlayancerit", "Dulkadiroğlu", "Ekinözü", "Elbistan", "Göksun", "Nurhak", "Onikişubat", "Pazarcık", "Türkoğlu"],
    "Karabük": ["Eflani", "Eskipazar", "Merkez", "Ovacık", "Safranbolu", "Yenice"],
    "Karaman": ["Ayrancı", "Başyayla", "Ermenek", "Kazımkarabekir", "Merkez", "Sarıveliler"],
    "Kars": ["Akyaka", "Arpaçay", "Digor", "Kağızman", "Merkez", "Sarıkamış", "Selim", "Susuz"],
    "Kastamonu": ["Abana", "Ağlı", "Araç", "Azdavay", "Bozkurt", "Cide", "Çatalzeytin", "Daday", "Devrekani", "Doğanyurt", "Hanönü", "İhsangazi", "İnebolu", "Küre", "Merkez", "Pınarbaşı", "Seydiler", "Şenpazar", "Taşköprü", "Tosya"],
    "Kayseri": ["Akkışla", "Bünyan", "Develi", "Felahiye", "Hacılar", "İncesu", "Kocasinan", "Melikgazi", "Özvatan", "Pınarbaşı", "Sarıoğlan", "Sarız", "Talas", "Tomarza", "Yahyalı", "Yeşilhisar"],
    "Kilis": ["Elbeyli", "Merkez", "Musabeyli", "Polateli"],
    "Kırıkkale": ["Bahşılı", "Balışeyh", "Çelebi", "Delice", "Karakeçili", "Keskin", "Merkez", "Sulakyurt", "Yahşihan"],
    "Kırklareli": ["Babaeski", "Demirköy", "Kofçaz", "Lüleburgaz", "Merkez", "Pehlivanköy", "Pınarhisar", "Vize"],
    "Kırşehir": ["Akçakent", "Akpınar", "Boztepe", "Çiçekdağı", "Kaman", "Merkez", "Mucur"],
    "Kocaeli": ["Başiskele", "Çayırova", "Darıca", "Derince", "Dilovası", "Gebze", "Gölcük", "İzmit", "Kandıra", "Karamürsel", "Kartepe", "Körfez"],
    "Konya": ["Ahırlı", "Akören", "Akşehir", "Altınekin", "Beyşehir", "Bozkır", "Cihanbeyli", "Çeltik", "Çumra", "Derbent", "Derebucak", "Doğanhisar", "Emirgazi", "Ereğli", "Güneysınır", "Hadim", "Halkapınar", "Hüyük", "Ilgın", "Kadınhanı", "Karapınar", "Karatay", "Kulu", "Meram", "Sarayönü", "Selçuklu", "Seydişehir", "Taşkent", "Tuzlukçu", "Yalıhüyük", "Yunak"],
    "Kütahya": ["Altıntaş", "Aslanapa", "Çavdarhisar", "Domaniç", "Dumlupınar", "Emet", "Gediz", "Hisarcık", "Merkez", "Pazarlar", "Simav", "Şaphane", "Tavşanlı"],
    "Malatya": ["Akçadağ", "Arapgir", "Arguvan", "Battalgazi", "Darende", "Doğanşehir", "Doğanyol", "Hekimhan", "Kale", "Kuluncak", "Pütürge", "Yazıhan", "Yeşilyurt"],
    "Manisa": ["Ahmetli", "Akhisar", "Alaşehir", "Demirci", "Gölmarmara", "Gördes", "Kırkağaç", "Köprübaşı", "Kula", "Salihli", "Sarıgöl", "Saruhanlı", "Selendi", "Soma", "Şehzadeler", "Turgutlu", "Yunusemre"],
    "Mardin": ["Artuklu", "Dargeçit", "Derik", "Kızıltepe", "Mazıdağı", "Midyat", "Nusaybin", "Ömerli", "Savur", "Yeşilli"],
    "Mersin": ["Akdeniz", "Anamur", "Aydıncık", "Bozyazı", "Çamlıyayla", "Erdemli", "Gülnar", "Mezitli", "Mut", "Silifke", "Tarsus", "Toroslar", "Yenişehir"],
    "Muğla": ["Bodrum", "Dalaman", "Datça", "Fethiye", "Kavaklıdere", "Köyceğiz", "Marmaris", "Menteşe", "Milas", "Ortaca", "Seydikemer", "Ula", "Yatağan"],
    "Muş": ["Bulanık", "Hasköy", "Korkut", "Malazgirt", "Merkez", "Varto"],
    "Nevşehir": ["Acıgöl", "Avanos", "Derinkuyu", "Gülşehir", "Hacıbektaş", "Kozaklı", "Merkez", "Ürgüp"],
    "Niğde": ["Altunhisar", "Bor", "Çamardı", "Çiftlik", "Merkez", "Ulukışla"],
    "Ordu": ["Akkuş", "Altınordu", "Aybastı", "Çamaş", "Çatalpınar", "Çaybaşı", "Fatsa", "Gölköy", "Gülyalı", "Gürgentepe", "İkizce", "Kabadüz", "Kabataş", "Korgan", "Kumru", "Mesudiye", "Perşembe", "Ulubey", "Ünye"],
    "Osmaniye": ["Bahçe", "Düziçi", "Hasanbeyli", "Kadirli", "Merkez", "Sumbas", "Toprakkale"],
    "Rize": ["Ardeşen", "Çamlıhemşin", "Çayeli", "Derepazarı", "Fındıklı", "Güneysu", "Hemşin", "İkizdere", "İyidere", "Kalkandere", "Merkez", "Pazar"],
    "Sakarya": ["Adapazarı", "Akyazı", "Arifiye", "Erenler", "Ferizli", "Geyve", "Hendek", "Karapürçek", "Karasu", "Kaynarca", "Kocaali", "Pamukova", "Sapanca", "Serdivan", "Söğütlü", "Taraklı"],
    "Samsun": ["19 Mayıs", "Alaçam", "Asarcık", "Atakum", "Ayvacık", "Bafra", "Canik", "Çarşamba", "Havza", "İlkadım", "Kavak", "Ladik", "Salıpazarı", "Tekkeköy", "Terme", "Vezirköprü", "Yakakent"],
    "Siirt": ["Baykan", "Eruh", "Kurtalan", "Merkez", "Pervari", "Şirvan", "Tillo"],
    "Sinop": ["Ayancık", "Boyabat", "Dikmen", "Durağan", "Erfelek", "Gerze", "Merkez", "Saraydüzü", "Türkeli"],
    "Sivas": ["Akıncılar", "Altınyayla", "Divriği", "Doğanşar", "Gemerek", "Gölova", "Gürün", "Hafik", "İmranlı", "Kangal", "Koyulhisar", "Merkez", "Suşehri", "Şarkışla", "Ulaş", "Yıldızeli", "Zara"],
    "Şanlıurfa": ["Akçakale", "Birecik", "Bozova", "Ceylanpınar", "Eyyübiye", "Halfeti", "Haliliye", "Harran", "Hilvan", "Karaköprü", "Siverek", "Suruç", "Viranşehir"],
    "Şırnak": ["Beytüşşebap", "Cizre", "Güçlükonak", "İdil", "Merkez", "Silopi", "Uludere"],
    "Tekirdağ": ["Çerkezköy", "Çorlu", "Ergene", "Hayrabolu", "Kapaklı", "Malkara", "Marmaraereğlisi", "Muratlı", "Saray", "Süleymanpaşa", "Şarköy"],
    "Tokat": ["Almus", "Artova", "Başçiftlik", "Erbaa", "Merkez", "Niksar", "Pazar", "Reşadiye", "Sulusaray", "Turhal", "Yeşilyurt", "Zile"],
    "Trabzon": ["Akçaabat", "Araklı", "Arsin", "Beşikdüzü", "Çarşıbaşı", "Çaykara", "Dernekpazarı", "Düzköy", "Hayrat", "Köprübaşı", "Maçka", "Of", "Ortahisar", "Sürmene", "Şalpazarı", "Tonya", "Vakfıkebir", "Yomra"],
    "Tunceli": ["Çemişgezek", "Hozat", "Mazgirt", "Merkez", "Nazımiye", "Ovacık", "Pertek", "Pülümür"],
    "Uşak": ["Banaz", "Eşme", "Karahallı", "Merkez", "Sivaslı", "Ulubey"],
    "Van": ["Bahçesaray", "Başkale", "Çaldıran", "Çatak", "Edremit", "Erciş", "Gevaş", "Gürpınar", "İpekyolu", "Muradiye", "Özalp", "Saray", "Tuşba"],
    "Yalova": ["Altınova", "Armutlu", "Çınarcık", "Çiftlikköy", "Merkez", "Termal"],
    "Yozgat": ["Akdağmadeni", "Aydıncık", "Boğazlıyan", "Çandır", "Çayıralan", "Çekerek", "Kadışehri", "Merkez", "Saraykent", "Sarıkaya", "Sorgun", "Şefaatli", "Yenifakılı", "Yerköy"],
    "Zonguldak": ["Alaplı", "Çaycuma", "Devrek", "Ereğli", "Gökçebey", "Kilimli", "Kozlu", "Merkez"],
}

AYNI_AD_ILCELER = {
    "Aksu", "Altinyayla", "Aydincik", "Ayvacik", "Bayat", "Bozkurt", "Edremit", "Eregli",
    "Golbasi", "Gonen", "Kale", "Kemalpasa", "Kemer", "Koprubasi", "Ortakoy", "Ovacik",
    "Pazar", "Pinarbasi", "Saray", "Ulubey", "Yenice", "Yenipazar", "Yenisehir",
    "Yesilyurt", "Merkez",
}


def slug_temiz(s):
    return re.sub(r"[^a-zA-Z0-9_]+", "", C.fold(s).replace(" ", "_")).title()


def ilce_slug_yap(ilce, il=None, varsayilan_il="İstanbul"):
    taban = slug_temiz(ilce)
    if il and C.fold(il) != C.fold(varsayilan_il) and slug_temiz(il) != taban and taban in AYNI_AD_ILCELER:
        return slug_temiz(il) + "_" + taban
    return taban


def ilce_eski_slug(ilce, il=None, varsayilan_il="İstanbul"):
    taban = slug_temiz(ilce)
    if not il or C.fold(il) == C.fold(varsayilan_il) or slug_temiz(il) == taban:
        return taban
    return slug_temiz(il) + "_" + taban


def ilce_dosya_haritasi(merkez=True):
    """Rehber dosya adı (`Sahinbey.html`, `Adiyaman_Golbasi.html`, `Kilis-Merkez.html`) -> `(il_slug, il_adi, ilce_adi)`."""
    harita = {}
    for il_adi, ilceler in IL_ILCE.items():
        il_slug = slug_temiz(il_adi)
        for ilce in ilceler:
            kayit = (il_slug, il_adi, ilce)
            harita[ilce_slug_yap(ilce, il_adi) + ".html"] = kayit
            harita.setdefault(ilce_eski_slug(ilce, il_adi) + ".html", kayit)
            harita.setdefault(f"{il_slug}-{slug_temiz(ilce)}.html", kayit)
        if merkez and "Merkez" in ilceler:
            harita.setdefault(il_slug + ".html", (il_slug, il_adi, "Merkez"))
    return harita


_ILCE_HARITA_CACHE = None


def rehber_il_ilce_bul(dosya_adi):
    """Rehber dosya adından `(il_slug, il_adi, ilce_adi_veya_None, tur)` döndürür."""
    global _ILCE_HARITA_CACHE
    if dosya_adi.endswith("-Tum-Ilceler.html"):
        slug = dosya_adi[:-len("-Tum-Ilceler.html")]
        return slug, il_adi_duzelt(slug, slug), None, "tum"
    if _ILCE_HARITA_CACHE is None:
        _ILCE_HARITA_CACHE = ilce_dosya_haritasi(merkez=True)
    bulunan = _ILCE_HARITA_CACHE.get(dosya_adi)
    if bulunan:
        return bulunan[0], bulunan[1], bulunan[2], "ilce"
    kucuk = dosya_adi.lower()
    for k, v in _ILCE_HARITA_CACHE.items():
        if k.lower() == kucuk:
            return v[0], v[1], v[2], "ilce"
    return None, None, None, None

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


# ---------- JSON veri katmanı okuyucuları (Şema v1 + v2 uyumlu) ----------
_PID_RE = re.compile(r"!1s([^!]+)")
_TARIH_RE = re.compile(r"(\d{2}\.\d{2}\.\d{4})")


def mekan_id(x):
    """Mekan kaydı için kararlı benzersiz kimlik (Google Place ID `!1s...` veya geri dönüş anahtarı)."""
    if x.get("id"):
        return str(x["id"])
    link = x.get("l") or ""
    m = _PID_RE.search(link)
    if m:
        return m.group(1)
    if link:
        return link
    return f"{x.get('n', '')}|{x.get('e', '')}|{x.get('b', '')}"


def html_meta_ve_v_oku(yol):
    """Tek bir rehber HTML dosyasından `(kisa_ad, tam_baslik, tarih, boyut_kb, V_dict)` döner."""
    import html as _html
    with open(yol, encoding="utf-8") as f:
        h = f.read()
    i = h.find("const V=")
    if i < 0:
        return None, None, None, 0, None
    v = json.JSONDecoder().raw_decode(h[i + 8:])[0]
    m_tam = re.search(r"<title>(.*?)</title>", h, re.S)
    tam_baslik = _html.unescape(m_tam.group(1).strip()) if m_tam else os.path.splitext(os.path.basename(yol))[0]
    m_ad = re.search(r"<title>([^<·–-]+)", h)
    ad = _html.unescape(m_ad.group(1).strip()) if m_ad else tam_baslik
    m_tar = re.search(r"Veri tarihi:\s*(\d{2}\.\d{2}\.\d{4})", h) or _TARIH_RE.search(h[-4000:]) or _TARIH_RE.search(h[:4000])
    tarih = m_tar.group(1) if m_tar else ""
    boyut_kb = os.path.getsize(yol) // 1024
    return ad, tam_baslik, tarih, boyut_kb, v


def html_const_v_oku(yol):
    """Tek bir rehber HTML dosyasından (baslik_ad, V_dict) döner."""
    ad, _baslik, _tarih, _kb, v = html_meta_ve_v_oku(yol)
    return ad, v


def il_rehber_coz(il_veri, dosya_adi):
    """Bir il JSON sözlüğünden (`schema_version` 1 veya 2) istenen rehberin `(meta, V_dict)` verisini çözer."""
    rehberler = il_veri.get("rehberler") or {}
    meta = rehberler.get(dosya_adi)
    if meta is None:
        slug = il_veri.get("slug") or ""
        if dosya_adi == f"{slug}-Tum-Ilceler.html":
            ogeler = [{k: v for k, v in x.items() if k != "id"} for x in il_veri.get("I", [])]
            il_adi = il_adi_duzelt(il_veri.get("il") or slug, slug)
            meta = {
                "dosya": dosya_adi,
                "slug": f"{slug}-Tum-Ilceler",
                "tur": "tum",
                "il": il_adi,
                "ilce": None,
                "ad": il_adi,
                "baslik": f"{il_adi} · Tüm İlçeler",
                "guncelleme": il_veri.get("guncelleme") or "",
                "O": il_veri.get("O", {}),
            }
            return meta, {"O": meta["O"], "I": ogeler}
        return None, None

    if "ids" in meta:
        havuz = {}
        for x in il_veri.get("ek", []):
            havuz[mekan_id(x)] = x
        for x in il_veri.get("I", []):
            havuz[mekan_id(x)] = x
        ham = [havuz[i] for i in meta["ids"] if i in havuz]
    else:
        ham = il_veri.get("I", [])

    ogeler = [{k: v for k, v in x.items() if k != "id"} for x in ham]
    o_dict = {ana: list(altlar) for ana, altlar in (meta.get("O") or il_veri.get("O") or {}).items()}
    for x in ogeler:
        a = x.get("A") or "Yemek"
        s = x.get("S")
        if s:
            altlar = o_dict.setdefault(a, [])
            if s not in altlar:
                altlar.append(s)
    return meta, {"O": o_dict, "I": ogeler}


def rehberleri_oku(il_klasoru=None):
    """`data/iller/*.json` katmanından tüm 681 rehberi `(dosya_adi, meta, V_dict)` olarak sırayla üretir."""
    il_dir = il_klasoru or DATA_IL_KLASOR
    json_dosyalar = sorted(glob.glob(os.path.join(il_dir, "*.json")))
    kayitlar = []
    for yol in json_dosyalar:
        with open(yol, encoding="utf-8") as f:
            d = json.load(f)
        rehberler = d.get("rehberler")
        if rehberler:
            for dosya_adi in rehberler:
                meta, v = il_rehber_coz(d, dosya_adi)
                if v is not None:
                    kayitlar.append((dosya_adi, meta, v))
        else:
            slug = d.get("slug") or os.path.splitext(os.path.basename(yol))[0]
            dosya_adi = f"{slug}-Tum-Ilceler.html"
            meta, v = il_rehber_coz(d, dosya_adi)
            if v is not None:
                kayitlar.append((dosya_adi, meta, v))
    kayitlar.sort(key=lambda t: t[0].lower())
    for k in kayitlar:
        yield k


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
