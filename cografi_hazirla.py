"""TÜRKPATENT 'Çıktı Al (Excel)' dosyasından cografi.json üretir.
Kullanım:  python cografi_hazirla.py tum_cografi_isaretler.xlsx      (gerekli: pip install openpyxl)"""
import sys,re,json,openpyxl
if len(sys.argv)<2:sys.exit('Kullanım: python cografi_hazirla.py <excel dosyası>')
TR=str.maketrans('İIıŞşĞğÜüÖöÇç','iiissgguuoocc')
def fold(t):return re.sub(r'[^a-z0-9]','',t.translate(TR).lower())
GRUP=[('Yemekler ve çorbalar',['Yemekler ve çorbalar']),
 ('Hamur işleri ve tatlılar',['Fırıncılık ve pastacılık mamulleri, hamur işleri, tatlılar']),
 ('Et ürünleri',['İşlenmiş ve işlenmemiş et ürünleri']),
 ('Peynirler',['Peynirler']),
 ('Süt ürünleri',['Peynirler ve tereyağı dışında kalan süt ürünleri']),
 ('Şekerleme ve çikolata',['Çikolata, şekerleme ve türevi ürünler']),
 ('Dondurma',['Dondurmalar ve yenilebilir buzlar']),
 ('İçecekler',['Alkolsüz içecekler']),
 ('Meyve, sebze ve mantar',['İşlenmiş ve işlenmemiş meyve ve sebzeler ile mantarlar']),
 ('Bal',['Bal']),
 ('Yağlar',['Tereyağı dâhil katı ve sıvı yağlar']),
 ('Çeşni ve soslar',['Yiyecekler için çeşni / lezzet vericiler, soslar ve tuz'])]
GI={u:i for i,(_,us) in enumerate(GRUP) for u in us}
ws=openpyxl.load_workbook(sys.argv[1]).active
rows=list(ws.iter_rows(values_only=True));h=[str(c).strip() for c in rows[0]]
ix={k:h.index(k) for k in ['Adı','Dosya No','Tescil Tarihi','Ürün Grubu','İl','Coğrafi Sınır','Durumu']}
out={};gor=set()
for r in rows[1:]:
    g=lambda k:(r[ix[k]] or '').strip() if isinstance(r[ix[k]],str) else (r[ix[k]] or '')
    if g('Durumu')!='Tescilli' or g('Ürün Grubu') not in GI or not g('İl') or g('İl')=='Türkiye':continue
    k=(g('Dosya No'),g('Adı'))
    if k in gor:continue
    gor.add(k)
    sn=g('Coğrafi Sınır');il=g('İl')
    il_=[x.strip() for x in sn.split(':',1)[1].split(',') if x.strip()] if ':' in sn else []
    yer='il geneli' if not il_ else (', '.join(il_) if len(il_)<=3 else '%d ilçe'%len(il_))
    yil=re.search(r'(\d{4})\s*$',str(g('Tescil Tarihi')))
    out.setdefault(fold(il),[]).append([GI[g('Ürün Grubu')],g('Adı'),yer,yil.group(1) if yil else ''])
for L in out.values():L.sort(key=lambda z:(z[0],fold(z[1])))
json.dump({'g':[a for a,_ in GRUP],'i':out},open('cografi.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('il:',len(out),' kayıt:',sum(len(v) for v in out.values()))
