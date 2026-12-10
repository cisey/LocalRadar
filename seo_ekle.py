"""SEO etiketleri + sitemap.xml + robots.txt uretir. Tekrar calistirilabilir (isaretli blogu gunceller).
Kullanim: LocalRadar klasorunde  python seo_ekle.py   (rehberleri yeniden urettikten sonra da calistir)"""
import re,glob,os,html
BASE='https://cisey.github.io/LocalRadar/'
OZEL={'index.html':'Türkiye\'nin yeme-içme rehberi: 81 il, 600+ ilçede Google puanı ve yorum sayısına göre en iyi restoran, kafe ve lokantalar.',
'kesfet.html':'Lezzet Atlası\'ın tüm keşif sayfaları: gizli cevherler, imza lezzetler, yürünebilir kümeler, yol üstü molalar ve daha fazlası.',
'ara.html':'Türkiye genelinde mekan, yemek ve ilçe ara; puana ve yoruma göre sırala.',
'yakinimda.html':'Bulunduğun yere en yakın yüksek puanlı restoran, kafe ve lokantalar.',
'yol.html':'Yolculukta güzergah üstündeki en iyi lezzet duraklarını bul.',
'dna.html':'Her ilin lezzet DNA\'sı: hangi yemek türleri öne çıkıyor?',
'kumeler.html':'Yürüyerek gezilebilecek yoğun lezzet kümeleri.',
'ustalar.html':'Tek bir işi yıllardır en iyi yapan ustalar ve mekanlar.',
'gizli.html':'Az bilinen ama yüksek puanlı gizli cevher mekanlar.',
'imza.html':'İllerin imza lezzetleri ve bunları yiyebileceğin yerler.',
'enler.html':'Türkiye\'nin en yüksek puanlı, en çok yorumlanan ve en popüler yerleri.',
'ulusal.html':'Türkiye genelinde en popüler restoran ve kafeler.',
'harita.html':'Türkiye haritasında il il yeme-içme rehberi.',
'bolge.html':'Bölge bölge yeme-içme haritası.',
'puanlama.html':'Lezzet Atlası mekanları nasıl puanlıyor ve sıralıyor? Güvenilir Skor, veri kaynakları ve filtreler.',
'gizlilik.html':'Lezzet Atlası gizlilik ve çerez bilgilendirmesi.',
'il.html':'İl sayfası: ilin en iyi mekanları, ilçeler, mahalleler, tescilli lezzetler ve gurman tavsiyeleri.',
'ilce.html':'İlçenin en yüksek puanlı yıldız mekanları.'}
SKIP={'mahalle.html','ulusal_sablon.html','404.html'}
def blok(url,title,desc,tur='website'):
    d=html.escape(desc,quote=True);t=html.escape(title,quote=True)
    return ('<!--seo--><meta name="description" content="%s"><link rel="canonical" href="%s">'
     '<meta property="og:type" content="%s"><meta property="og:site_name" content="Lezzet Atlası"><meta property="og:locale" content="tr_TR">'
     '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">'
     '<meta name="twitter:card" content="summary"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><!--/seo-->')%(d,url,tur,t,d,url,t,d)
SRI={
'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css':'sha384-sHL9NAb7lN7rfvG5lfHpm643Xkcjzp4jFvuavGOndn6pjVqS6ny56CAt3nsEVT4H',
'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js':'sha384-cxOPjt7s7Iz04uaHJceBmS+qpjv2JkIHNVcuOrM+YHwZOmJGBXI00mdUXEq65HTH',
'https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css':'sha384-pmjIAcz2bAn0xukfxADbZIb3t8oRT9Sv0rvO+BR5Csr6Dhqq+nZs59P0pPKQJkEV',
'https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css':'sha384-wgw+aLYNQ7dlhK47ZPK7FRACiq7ROZwgFNg0m04avm4CaXS+Z9Y7nMu8yNjBKYC+',
'https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js':'sha384-eXVCORTRlv4FUUgS/xmOyr66XBVraen8ATNLMESp92FKXLAMiKkerixTiBvXriZr'}
import json
def sri_ekle(h):
    for u,x in SRI.items():h=h.replace(u+'">',u+'" integrity="'+x+'" crossorigin="anonymous">')
    return h
def itemlist(h,url,ad):
    m=h.find('const V=')
    if m<0:return ''
    try:V=json.JSONDecoder().raw_decode(h[m+8:])[0]
    except Exception:return ''
    L=[x for x in V.get('I',[]) if not x.get('u')]
    L.sort(key=lambda x:-x.get('s',0));L=L[:10]
    if not L:return ''
    d={"@context":"https://schema.org","@type":"ItemList","name":ad+" · Lezzet Atlası","url":url,"itemListElement":[{"@type":"ListItem","position":i+1,"name":x['n']} for i,x in enumerate(L)]}
    return '<!--ld--><script type="application/ld+json">'+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+'</script><!--/ld-->'
GA=re.compile(r'(?:<!-- Google tag \(gtag\.js\) -->\s*)?<script async src="https://www\.googletagmanager\.com/gtag/js\?id=G-8E6VV7GT3C"></script>\s*<script>.*?</script>',re.S)
TEMA_JS="<script>/*temaSenkron*/(function(){function u(){try{var v=localStorage.getItem('tema');if(v!=='light'&&v!=='dark')return;document.documentElement.dataset.tema=v;var k=v==='dark';document.querySelectorAll('.tema-btn,#temaBtn').forEach(function(b){b.textContent=k?'\\u2600\\uFE0F Açık':'\\uD83C\\uDF19 Koyu';b.setAttribute('aria-label',k?'Açık temaya geç':'Koyu temaya geç')})}catch(e){}}addEventListener('pageshow',function(e){if(e.persisted)u()});addEventListener('storage',function(e){if(e.key==='tema')u()});document.addEventListener('visibilitychange',function(){if(!document.hidden)u()})})();</script>"
def uygula(fn,url,desc,ld_ad=None):
    h=open(fn,encoding='utf-8',errors='surrogateescape').read()
    h=sri_ekle(h)
    if '/*temaSenkron*/' not in h and re.search(r"getItem\('tema'\)",h) and '</body>' in h:
        k=h.rfind('</body>');h=h[:k]+TEMA_JS+h[k:]
    h=GA.sub('',h).replace('<script src="/LocalRadar/cerez.js"></script>','')
    m=re.search(r'<title>([^<]*)</title>',h)
    if not m:return False
    title=html.unescape(m.group(1))
    h=re.sub(r'<!--seo-->.*?<!--/seo-->','',h,flags=re.S)
    m=re.search(r'<title>([^<]*)</title>',h)
    h=re.sub(r'<!--ld-->.*?<!--/ld-->','',h,flags=re.S)
    ld=itemlist(h,url,ld_ad) if ld_ad else ''
    h=h[:m.end()]+blok(url,title,desc)+ld+h[m.end():]
    open(fn,'w',encoding='utf-8',errors='surrogateescape').write(h);return True
urls=[]
for fn in sorted(glob.glob('*.html')):
    if fn in SKIP:continue
    if fn=='il.html':
        uygula(fn,BASE+'il.html',OZEL[fn]);urls.append(BASE+fn);continue
    u=BASE if fn=='index.html' else BASE+fn
    if uygula(fn,u,OZEL.get(fn,'Lezzet Atlası · yeme-içme keşif rehberi.')):urls.append(u)
import sys
ZORLA = '--zorla' in sys.argv
n=0
for fn in sorted(glob.glob('rehberler/*.html')):
    fn=fn.replace('\\','/')
    u=BASE+fn
    if not ZORLA:
        bas_parca=open(fn,encoding='utf-8',errors='ignore').read(4096)
        if '<!--seo-->' in bas_parca:
            urls.append(u);n+=1;continue
    ad=re.search(r'<title>([^<·–-]+)',open(fn,encoding='utf-8',errors='ignore').read())
    ad=(ad.group(1).strip() if ad else os.path.basename(fn)[:-5])
    if fn.endswith('-Tum-Ilceler.html'):desc='%s genelinde en çok beğenilen restoran, kafe ve lokantalar; Google puanı, yorum sayısı ve ilçeye göre sıralı rehber.'%ad
    else:desc='%s ilçesinde en çok beğenilen restoran, kafe ve lokantalar; Google puanı ve yorum sayısına göre sıralı rehber.'%ad
    if uygula(fn,u,desc,ad):urls.append(u);n+=1
p=0
for fn in sorted(glob.glob('populer/*.html')):
    fn=fn.replace('\\','/')
    if not ZORLA:
        bas_parca=open(fn,encoding='utf-8',errors='ignore').read(4096)
        if '<!--seo-->' in bas_parca:
            urls.append(BASE+fn);p+=1;continue
    h=open(fn,encoding='utf-8',errors='ignore').read();m=re.search(r'<title>([^<]*)</title>',h)
    ad=html.unescape(m.group(1)).split('·')[0].strip() if m else os.path.basename(fn)[:-5]
    if uygula(fn,BASE+fn,'%s için en popüler yerler ve yenilecek lezzetler: Google puanı ve yorum sayısına göre sıralı Lezzet Atlası listesi.'%ad):urls.append(BASE+fn);p+=1
# il sayfalari
ils=re.search(r'const IL_SAYFA = \[(.*?)\]',open('index.html',encoding='utf-8').read(),re.S)
if ils:
    from urllib.parse import quote
    for il in re.findall(r'"([^"]+)"',ils.group(1)):urls.append(BASE+'il.html?il='+quote(il))
# --- Rehber filtrelerini katlanir yap (tekrar calistirilabilir) ---
FA='  <input id="mq" type="hidden">\n  <div class="frow">'
FA2='  <input id="mq" type="hidden">\n  <details class="fdr" id="fdr"><summary>⚙️ Filtrele · Sırala</summary>\n  <div class="frow">'
FB='  <button class="reset" onclick="tumVerileriTemizle()">↺ Sıfırla</button>\n</div>'
FB2='  <button class="reset" onclick="tumVerileriTemizle()">↺ Sıfırla</button>\n  </details>\n</div>'
FCSS='.fdr summary{list-style:none;cursor:pointer;font-size:13.5px;font-weight:700;color:var(--accent);padding:9px 14px;border:1px solid var(--line);border-radius:12px;background:var(--card);text-align:center}.fdr summary::-webkit-details-marker{display:none}.fdr[open] summary{margin-bottom:8px}.fdr>*:not(summary){margin-top:8px}.fdr>.frow:first-of-type{margin-top:0}'
FJS='<script>(function(){var d=document.getElementById("fdr");if(d&&innerWidth>=700)d.open=true})()</script>'
fk=0
if ZORLA:
    for fn in glob.glob('rehberler/*.html'):
        h=open(fn,encoding='utf-8',errors='surrogateescape').read()
        if 'class="fdr"' in h or FA not in h or FB not in h:continue
        h=h.replace(FA,FA2,1).replace(FB,FB2,1)
        j=h.rfind('</style>',0,h.index('<div class="filters">'))
        h=h[:j]+FCSS+h[j:]
        k=h.rfind('</body>')
        h=h[:k]+FJS+h[k:]
        open(fn,'w',encoding='utf-8',errors='surrogateescape').write(h);fk+=1
print('filtre katlanir yapildi',fk)

sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>%s</loc></url>\n'%html.escape(u) for u in dict.fromkeys(urls))+'</urlset>\n'
open('sitemap.xml','w',encoding='utf-8').write(sm)
open('robots.txt','w').write('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
print('sitemap',len(set(urls)),'rehber',n,'populer',p)
