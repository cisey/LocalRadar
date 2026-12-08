"""İl sayfası -> il.html (il.html?il=Gaziantep). Repo kökünden: python3 il_uret.py"""
import re,json,collections,statistics
from ortak import C, DATA_ILCE_LISTESI, HARIC, gtag_oku, guvenli_yaz, illeri_oku, kara, temiz
KISMI=300
il_yer=collections.defaultdict(list);il_k=collections.defaultdict(collections.Counter);il_p=collections.defaultdict(list);il_y=collections.defaultdict(list);ad={}
for il, a, v in illeri_oku():
    ad[il]=a
    for x in v['I']:
        if x.get('u') or x.get('S') not in C.POPULER_KATEGORIES if False else (x.get('u') or x.get('S') not in C.POPULER_KATEGORILER):continue
        n0=C._PUA.sub('',x['n']).strip();t=C._PUA.sub('',x.get('t') or '')
        if C._zincir_mi(n0) or kara(n0,t) or HARIC.search(C.fold(n0)):continue
        try:p=float(str(x['p']).replace(',','.'))
        except:continue
        if not(0<p<=5):continue
        il_yer[il].append(dict(ad=temiz(n0),p=p,y=x.get('y') or 0,S=x['S'],c=(x.get('c') or '').strip(),l=x.get('l') or '',tg=t));il_k[il][x['S']]+=1;il_p[il].append(p);il_y[il].append(x.get('y') or 0)
tum=collections.Counter()
for c in il_k.values():tum.update(c)
N=sum(tum.values());kats=[k for k,_ in tum.most_common()]
trpay={k:tum[k]/N for k in kats}
trp=statistics.median([p for L in il_p.values() for p in L]);try_=statistics.median([y for L in il_y.values() for y in L])
iller=[]
for il in sorted(il_k,key=lambda a:ad[a].replace('İ','I').lower()):
    n=sum(il_k[il].values())
    if n<20:continue
    pay={k:round(100*il_k[il][k]/n,1) for k in kats}
    iller.append(dict(f=il,il=ad[il],n=n,kismi=n<KISMI,pay=pay,endeks={k:round(pay[k]/100/trpay[k],2) for k in kats},p=round(statistics.median(il_p[il]),2),y=int(statistics.median(il_y[il]))))
D=[]
def tr(x):return format(x,',').replace(',','.')
def fm(x):return str(round(x,1)).replace('.',',')
uyg=[k for k in kats if trpay[k]>=0.03]
for d in iller:
    P=il_yer[d['f']]
    t=max(P,key=lambda r:r['y']);A=[t['ad'],tr(t['y'])+' yorum',t['l']];B=None
    for mn in (300,100,30):
        c=[r for r in P if r['y']>=mn]
        if c:
            u=max(c,key=lambda r:(r['p'],r['y']));B=[u['ad'],'★ '+fm(u['p'])+' · '+tr(u['y'])+' yorum',u['l']];break
    top=max(uyg,key=lambda k:d['endeks'][k])
    D.append(dict(il=d['il'],f=d['f'],n=d['n'],p=d['p'],y=d['y'],k=d['kismi'],a=A,b=B,t=[top,'Türkiye ortalamasının '+fm(d['endeks'][top])+' katı']))

# --- ilceler ve "Neler yenir?" sayfalari ---
import os
nz=lambda t:re.sub(r'[^a-z0-9]','',C.fold(t))
dosyalar=set(os.listdir('rehberler'))
with open(DATA_ILCE_LISTESI, encoding='utf-8') as dosya:
    ilce_dizini = json.load(dosya)['rehberler']
ilceler = collections.defaultdict(list)
for satir in ilce_dizini:
    f = satir['f']
    if satir['t'] or f not in dosyalar:
        continue
    ilceler[nz(satir['il'])].append([
        satir['ilce'] or 'Merkez', f, satir['n'], os.path.isfile('populer/'+f)
    ])
popl=set(json.load(open('populer.json',encoding='utf-8'))) if os.path.exists('populer.json') else set()
for d in D:
    L=ilceler[nz(d['il'])]
    L.sort(key=lambda x:-x[2]);d['ic']=L;d['pop']=int((d['f']+'-Tum-Ilceler.html') in popl and os.path.exists('populer/'+d['f']+'.html'))

# --- acilir menu onizlemeleri: uretilmis sayfalardan ilk 3 ---
def _v(f):
    h=open(f,encoding='utf-8').read();return json.loads(re.search(r'id="veri"[^>]*>(.*?)</script>',h,re.S).group(1))
def _alt(ilce,kat,p,y):return ' · '.join(x for x in (ilce,kat,'★ '+fm(p)+' · '+tr(y)+' yorum') if x)
ONZ={}
try:
    gz=_v('gizli.html')['secki'];ic=_v('ilce.html')['secki'];ul=_v('ulusal.html');us=_v('ustalar.html')['gruplar'];im=_v('imza.html')['iller']
    def ekle(k,il,ad,alt,link):ONZ.setdefault(nz(il),{}).setdefault(k,[]).append([ad,alt,link])
    for x in gz:ekle('gizli',x['il'],x['ad'],_alt(x['ilce'],x['kat'],x['puan'],x['yorum']),x['link'])
    for x in ic:ekle('ilce',x['il'],x['ad'],_alt(x['ilce'],x['kat'],x['puan'],x['yorum']),x['link'])
    gor=set()
    for x in ul['zirve']+ul['secki']:
        if (x['il'],x['ad']) in gor:continue
        gor.add((x['il'],x['ad']));ekle('pop',x['il'],x['ad'],_alt(x['ilce'],x['kat'],x['puan'],x['yorum']),x['link'])
    for g in us:
        for x in g['liste']:ekle('usta',x['il'],x['ad'],g['ad']+' · '+_alt(x['ilce'],'',x['puan'],x['yorum']),x['link'])
    for k,v in im.items():
        for z in v['i'][:3]:
            m=z['m'][0];ekle('imza',k,z['k']+' ('+fm(z['e'])+'x)',m[0]+' · '+m[3]+' · ★ '+fm(m[1])+' · '+tr(m[2])+' yorum',m[4])
    for kk,v in ONZ.items():
        if 'usta' in v:v['usta']=sorted(v['usta'],key=lambda r:-int(re.sub(r'\D','',r[1].split('·')[-1]) or 0))
except Exception as ex:print('onizleme okunamadi:',ex)
for d in D:d['o']={k:v[:3] for k,v in ONZ.get(nz(d['il']),{}).items()}
S=open('ulusal_sablon.html',encoding='utf-8').read()
S=re.sub(r'<div class="sek">.*?</div>\n','',S,flags=re.S)
S=S.replace("Türkiye'nin En Popüler Yerleri · Local Radar","İl Sayfası · Local Radar").replace("🏆 Türkiye'nin En Popüler Yerleri","📍 İl")
a=S.index('<div class="fl">');b=S.index('</div>',a)+6
S=S[:a]+'<div class="fl"><select id="ilsec" aria-label="İl seç"></select></div>'+S[b:]
a=S.index('<div class="not">');b=S.index('</div>',a)+6;S=S[:a]+S[b:]
CSS='''.kb{font-size:12px;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--gold);margin:18px 2px 8px}
.iz{display:grid;grid-template-columns:1fr 1fr;gap:8px}.iz a{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:11px 12px;text-decoration:none;color:inherit}
.iz u{text-decoration:none;font-size:22px;display:block;margin-bottom:2px}.iz b{display:block;font-size:14px}.iz small{display:block;color:var(--muted);font-size:11.5px;line-height:1.3;margin-top:2px}
.ys{display:flex;gap:10px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:13px;padding:10px 12px;margin-bottom:7px;text-decoration:none;color:inherit}
.ys b{display:block;font-size:14.5px}.ys small{color:var(--muted);font-size:12px}.ys em{font-style:normal;font-size:20px}
.iz.g3.d2{grid-template-columns:1fr 1fr}#mahf{display:block}#mahf select{width:100%;flex:none;margin-top:8px}#mahf select:first-child{margin-top:0}#mres{margin-bottom:6px}.mh2{font-size:12px;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--gold);margin:12px 2px 8px}.ys2{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:9px 12px;margin-bottom:6px;text-decoration:none;color:inherit}.ys2 b{display:block;font-size:14px}.ys2 small{color:var(--muted);font-size:12px}.dh2{display:block;width:100%;background:var(--btn);color:var(--text);border:1px solid var(--line);border-radius:12px;padding:11px;font:inherit;font-weight:700;cursor:pointer;margin-bottom:6px}.alt3{text-align:center;font-size:11.5px;color:var(--muted);margin:14px 0 6px;line-height:1.7}.alt3 a{color:var(--muted)}.cgn{margin-top:6px}.cgn summary{cursor:pointer;font-size:12px;font-weight:700;color:var(--ac,#38bdf8)}.cgv{display:block;margin:5px 0 0 6px;font-size:13px;text-decoration:none;color:inherit}.cgv small{display:block;opacity:.7}.cgb{margin:10px 0;padding:8px 14px;border-radius:10px;border:1px solid currentColor;background:none;color:inherit;font:inherit;font-weight:700;cursor:pointer}.cgh{font-size:12px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--gold);margin:12px 4px 4px}.cgr{padding:8px 10px;border-top:1px solid var(--line)}.cgr b{display:block;font-size:14px}.cgr small{color:var(--muted);font-size:12px}.cgk{text-align:center;font-size:11.5px;color:var(--muted);margin-top:12px}.cgk a{color:var(--muted)}.bos{padding:12px 14px;color:var(--muted);font-size:13.5px;text-align:center}.alt2{text-align:center;font-size:12.5px;color:var(--muted);margin-top:18px;line-height:1.7}.alt2 a{color:var(--accent);text-decoration:none}
.rk{margin-top:16px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;font-size:12.5px;color:var(--soft)}.rk b{color:var(--gold)}
#ilsec{width:100%}.iz.b2 a.ust{border-color:rgba(251,191,36,.45);background:linear-gradient(135deg,rgba(251,191,36,.12),rgba(249,115,22,.08))}.iz.b2 b{font-size:15.5px}.iz.g3{grid-template-columns:1fr 1fr 1fr;margin-top:10px}.iz.g3 a{text-align:center;padding:10px 6px}.iz.g3 b{font-size:12.5px}.ac2{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;margin-bottom:8px;overflow:hidden;text-decoration:none;color:inherit}.ac2 summary,a.ac2{display:flex;align-items:center;gap:12px;padding:12px;cursor:pointer;list-style:none}.ac2 summary::-webkit-details-marker{display:none}.ac2 .e{font-size:22px}.ac2 .t{flex:1}.ac2 .t b{display:block;font-size:14.5px}.ac2 .t small{color:var(--muted);font-size:12px}.ac2 .ch{color:var(--muted);font-size:20px;transition:transform .2s}.ac2[open] .ch{transform:rotate(90deg)}.ac2 .ic{padding:0 10px 10px}.ac2 .ys{margin-bottom:6px}.ac2 .tm{display:block;text-align:center;color:var(--accent);font-size:13px;font-weight:700;padding:8px;text-decoration:none}.ch{display:flex;flex-wrap:wrap;gap:7px}.ch .c{display:inline-flex;background:var(--card);border:1px solid var(--line);border-radius:99px;overflow:hidden;font-size:13px;font-weight:700}.ch .c a{padding:7px 12px;text-decoration:none;color:inherit}.ch .c a.p{padding-left:8px;border-left:1px solid var(--line);font-weight:400}h1{margin-bottom:2px}</style>'''
CSS=CSS.replace('</style>','''
.il-gecis{margin:14px 0 8px}
.il-gecis .ch a{display:inline-flex;align-items:center;min-height:40px}
.il-gecis p{color:var(--muted);font-size:13px;margin:0 2px 8px}
.mahalle-kesfet{width:100%;margin:14px 0;text-align:left;font:inherit;cursor:pointer}
.mahalle-satir{display:flex;align-items:center;gap:12px;padding:12px}
.mahalle-panel{box-sizing:border-box;width:min(560px,calc(100vw - 24px));max-height:min(680px,calc(100dvh - 24px));margin:auto;padding:0;border:1px solid var(--line);border-radius:18px;background:var(--card);color:var(--text);overflow:hidden}
.mahalle-panel[open]{display:grid;grid-template-rows:auto auto minmax(0,1fr)}
.mahalle-panel::backdrop{background:rgba(8,15,28,.60)}
html:has(.mahalle-panel[open]){overflow:hidden}
.mahalle-baslik{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid var(--line)}
.mahalle-baslik h2{font-size:17px;margin:0}
.mahalle-baslik button{min-height:44px;padding:0 12px;border:1px solid var(--line);border-radius:12px;background:var(--btn);color:var(--text);font:inherit;cursor:pointer}
.mahalle-panel #mahf{padding:12px 14px 0}
.mahalle-sonuclar{padding:0 14px 8px;overflow:auto;overscroll-behavior:contain}
.mahalle-panel #mres{min-height:24px}
.secim-onizleme{display:block;margin-top:4px;color:var(--text);font-size:12px;line-height:1.4}
.kesif-izgara{display:grid;gap:8px}
.kesif-izgara .ac2{align-self:start;margin:0}
@media(min-width:760px){.kesif-izgara{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style>''')
S=S.replace('</style>',CSS,1)
try:
    CGD=json.load(open('cografi.json',encoding='utf-8'))
except Exception:
    CGD={'g':[],'i':{}}
for _d in D:_d['cg']=CGD['i'].get(re.sub(r'[^a-z0-9]','',C.fold(_d['il'])),[])

# --- Tescilli urun -> mekan eslestirme (Nerede yenir?) ---
_SW=set('geleneksel usulu yoresel ve ile yaprak el yapimi ozel tatlisi corbasi'.split())
def _cid(l):
    m=re.search(r'1s0x[0-9a-f]+:0x([0-9a-f]+)',l or '')
    return str(int(m.group(1),16)) if m else ''
def _stems(name,ilad):
    out=[]
    for alt in name.split('/'):
        ilf=re.sub(r'[^a-z0-9]','',C.fold(ilad))
        tk=[w for w in re.findall(r'[a-z0-9]+',C.fold(alt)) if w not in ilf and w!=ilf and w not in ('antep','maras','urfa','icel') and w not in _SW and len(w)>2]
        tk=tk[-2:]
        if tk:out.append([(' '+w+' ') if len(w)<5 else (' '+w[:max(4,len(w)-2)]) for w in tk])
    return out
def _eslestir(d):
    P=[r for r in il_yer[d['f']] if r['y']>=30 and r['p']>=4.2 and _cid(r['l'])]
    for r in P:r['_f']=' '+re.sub(r'[^a-z0-9]+',' ',C.fold(r['ad']+' '+r.get('c','')+' '+r.get('tg','')))+' ';r['_s']=r['y']/(r['y']+50)*r['p']+50/(r['y']+50)*4.0
    res=[]
    for it in d['cg']:
        v=[]
        if it[0]<=7:
            ss=_stems(it[1],d['il'])
            if ss:
                M=sorted([r for r in P if any(all(w in r['_f'] for w in a) for a in ss)],key=lambda r:-r['_s'])
                sg=set()
                for r in M:
                    if r['ad'] in sg:continue
                    sg.add(r['ad']);v.append([r['ad'],_cid(r['l']),r['p'],r['y']])
                    if len(v)==3:break
        res.append(list(it[:4])+[v])
    d['cg']=res
for _d in D:_eslestir(_d)
try:GMD=json.load(open('gurman.json',encoding='utf-8'))
except Exception:GMD={}
for _d in D:
    _g=GMD.get(re.sub(r'[^a-z0-9]','',C.fold(_d['il'])),[]);_d['gm']=sorted(_g,key=lambda r:(-(1 if len(r)>5 else 0),-(r[6] if len(r)>6 else 0)))
JS='''<script>
(function(){var D=%s,$=function(i){return document.getElementById(i)};
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var param=new URLSearchParams(location.search),q=param.get("il")||"",cur=D.find(function(x){
 return x.il.toLocaleLowerCase("tr")===q.toLocaleLowerCase("tr")||x.f.toLowerCase()===q.toLowerCase()
});
var s=$("ilsec");s.innerHTML='<option value="">İl seç…</option>'+D.map(function(x){return'<option value="'+esc(x.il)+'"'+(cur&&cur.il==x.il?" selected":"")+'>'+esc(x.il)+'</option>'}).join("");
s.onchange=function(){if(s.value)location.href="il.html?il="+encodeURIComponent(s.value)};
$("say").textContent="";["sf","df"].forEach(function(i){var e=$(i);if(e)e.style.display="none"});
if(!cur){$("ac").textContent="Bir il seç, o ilin bütün sayfalarını tek yerden gör.";$("liste").innerHTML="";return}
document.title=cur.il+" · Local Radar";document.querySelector("h1").textContent="📍 "+cur.il;
$("ac").textContent=cur.t[0]+" öne çıkıyor · "+cur.t[1].replace(/ · %%.*$/,"");
function mahalleleriBagla(){
var panel=$("mahalle-panel"),ac=$("mahalle-ac"),ils=$("ilcesec"),ms=$("mahsec"),R=$("mres"),kaydir=$("mahalle-sonuclar");
var adim=12,V=null,lim=adim,istek;
function fold(s){return String(s).replace(/İ/g,"i").replace(/I/g,"ı").toLowerCase().replace(/ı/g,"i").replace(/ş/g,"s").replace(/ğ/g,"g").replace(/ü/g,"u").replace(/ö/g,"o").replace(/ç/g,"c")}
function tr(x){return String(x).replace(/\\B(?=(\\d{3})+(?!\\d))/g,".")}
function az(a,b){return fold(a)<fold(b)?-1:1}
function kaydet(secimiKoru){
 var u=new URL(location.href);
 u.searchParams.delete("ilce");u.searchParams.delete("mahalle");
 if(secimiKoru&&ils.value){
  u.searchParams.set("ilce",ils.value);
  if(ms.value!=="")u.searchParams.set("mahalle",V.i[ils.value][+ms.value][0]);
 }
 history.replaceState(history.state,"",u);
}
function ilceSec(mahalle){
 R.replaceChildren();ms.style.display=ils.value?"block":"none";kaydir.scrollTop=0;
 if(!ils.value)return;
 var A=V.i[ils.value];
 ms.innerHTML='<option value="">Tüm mahalleler</option>'+A.map(function(z,i){return[z,i]}).sort(function(a,b){return az(a[0][0],b[0][0])}).map(function(p){return'<option value="'+p[1]+'">'+esc(p[0][0])+' ('+p[0][1]+' yer)</option>'}).join("");
 var i=mahalle?A.findIndex(function(z){return z[0]===mahalle}):-1;
 ms.value=i<0?"":String(i);lim=adim;goster();
}
function yukle(){
 R.textContent="Mahalleler yükleniyor…";
 if(istek)return;
 istek=fetch("mahalle/"+encodeURIComponent(cur.f)+".json").then(function(r){
  if(!r.ok)throw new Error("Mahalle verisi alınamadı");
  return r.json();
 }).then(function(j){
  V=j;
  ils.innerHTML='<option value="">İlçe seç…</option>'+Object.keys(V.i).sort(az).map(function(n){return'<option value="'+esc(n)+'">'+esc(n)+' ('+V.i[n].length+' mahalle)</option>'}).join("");
  ils.disabled=false;
  if(panel.open)secimiYukle();
 }).catch(function(){
  istek=null;
  if(!panel.open)return;
  R.textContent="Mahalleler yüklenemedi. ";
  var tekrar=document.createElement("button");tekrar.type="button";tekrar.textContent="Tekrar dene";tekrar.onclick=yukle;R.append(tekrar);
 });
}
function secimiYukle(){
 var secim=new URLSearchParams(location.search),ilce=secim.get("ilce");
 ils.value=Object.hasOwn(V.i,ilce)?ilce:"";
 ilceSec(secim.get("mahalle"));
}
function paneliAc(){
 if(panel.open)return;
 panel.showModal();
 if(V)secimiYukle();else yukle();
}
ac.onclick=paneliAc;
$("mahalle-kapat").onclick=function(){panel.close()};
panel.onclose=function(){
 kaydet(false);
 ils.value="";ms.replaceChildren();ms.style.display="none";R.replaceChildren();
 kaydir.scrollTop=0;lim=adim;
 ac.focus({preventScroll:true});
};
ils.onchange=function(){ilceSec("");kaydet(true)};
var BC={};function sk(r){var p=+r[1]||0,y=+r[2]||0;return p?(y*p+215)/(y+50):0}
function birles(n){if(BC[n])return BC[n];var m={},L=[];V.i[n].forEach(function(z){z[2].forEach(function(r){var k=r[4]||r[0];if(!m[k]){m[k]=1;L.push(r)}})});L.sort(function(a,b){return sk(b)-sk(a)});return BC[n]=[n+" · tüm mahalleler",L.length,L]}
ms.onchange=function(){lim=adim;kaydir.scrollTop=0;goster();kaydet(true)};
function goster(){if(!ils.value||!V){R.innerHTML="";return}var z=ms.value===""?birles(ils.value):V.i[ils.value][+ms.value],L=z[2].slice(0,lim);
var GC={};(cur.gm||[]).forEach(function(g){if(g[5])GC[g[5]]=1});R.innerHTML='<div class="mh2">'+esc(z[0])+' · '+z[1]+' yer</div>'+L.map(function(r){return'<a class="ys2" target="_blank" rel="noopener" href="https://www.google.com/maps?cid='+r[4]+'"><b>'+(GC[r[4]]?'🎖️ ':'')+esc(r[0])+'</b><small>'+esc(V.k[r[3]])+(r[1]?' · ★ '+String(r[1]).replace(".",",")+' · '+tr(r[2])+' yorum':' · puan yok')+'</small></a>'}).join("")+(z[2].length>lim?'<button class="dh2" id="dah2">Daha fazla göster ('+(z[2].length-lim)+')</button>':"");
var d=$("dah2");if(d)d.onclick=function(){
 var onceki=lim;lim+=adim;goster();
 var sonraki=R.querySelectorAll(".ys2")[onceki];
 if(sonraki)sonraki.focus();
}}
if(param.get("ilce"))paneliAc();
}
var e=encodeURIComponent(cur.il),h="";
var O=cur.o||{};
h+='<div class="iz b2">'+(cur.pop?'<a class="ust" href="populer/'+encodeURIComponent(cur.f)+'.html"><u>🥘</u><b>Neler Yenir?</b><small>İlin popüler yerleri</small></a>':"")+'<a class="ust" href="rehberler/'+encodeURIComponent(cur.f)+'-Tum-Ilceler.html"><u>📖</u><b>Tüm mekânları listele</b><small>İl rehberi</small></a></div>';
if(cur.ic&&cur.ic.length)h+='<section class="il-gecis" aria-labelledby="ilceler-baslik"><h2 class="kb" id="ilceler-baslik">İlçeler</h2><p>Mekân, yemek veya mahalle aramak için bir ilçe seç.</p><div class="ch">'+cur.ic.map(function(z){return'<span class="c"><a href="rehberler/'+encodeURIComponent(z[1])+'">'+esc(z[0])+'</a>'+(z[3]?'<a class="p" title="Neler yenir?" aria-label="'+esc(z[0])+' için neler yenir?" href="populer/'+encodeURIComponent(z[1])+'">🥘</a>':"")+'</span>'}).join("")+"</div></section>";
h+='<button type="button" class="ac2 mahalle-kesfet mahalle-satir" id="mahalle-ac" aria-haspopup="dialog" aria-controls="mahalle-panel"><span class="e" aria-hidden="true">🏘️</span><span class="t"><b>Mahalleye göre bak</b><small>İlçe ve mahalle seçerek mekânları gör</small></span><span class="ch" aria-hidden="true">›</span></button>';
h+='<dialog class="mahalle-panel" id="mahalle-panel" aria-labelledby="mahalle-baslik"><div class="mahalle-baslik"><h2 id="mahalle-baslik">Mahalleye göre bak</h2><button type="button" id="mahalle-kapat" autofocus>Kapat</button></div><div class="fl" id="mahf"><select id="ilcesec" aria-label="Mahalleler için ilçe seç" disabled><option value="">İlçe seç…</option></select><select id="mahsec" aria-label="Mahalle seç" style="display:none"></select></div><div id="mahalle-sonuclar" class="mahalle-sonuclar"><div id="mres" aria-live="polite"></div></div></dialog>';
var A=[["gizli","💎","Gizli Cevherler","Az bilinen, çok iyi","gizli.html?il="+e],["ilce","⭐","İlçe Yıldızları","Her ilçenin en iyisi","ilce.html?il="+e],["usta","🍽️","Tek İşin Ustaları","Tek yemeğe odaklı yerler","ustalar.html?il="+e],["pop","🏆","En Popülerler","İlin zirvesi","ulusal.html?il="+e],["imza","🍢","İmza Lezzetler","Bu ilin öne çıkan yemekleri","imza.html?il="+e]];
A=[A[4],A[0],A[1],A[2],A[3]];
h+='<h2 class="kb">Bu ilde keşfet</h2><div class="kesif-izgara">';
A.forEach(function(k){var L=O[k[0]];
 if((!L||!L.length)&&k[0]=="imza"){h+='<details class="ac2"><summary><span class="e">'+k[1]+'</span><span class="t"><b>'+k[2]+'</b><small>'+k[3]+'</small></span><span class="ch">›</span></summary><div class="ic"><div class="bos">Bu il için belirgin bir imza yemeği çıkmadı.</div></div></details>';return}
 if(!L||!L.length){h+='<a class="ac2" href="'+k[4]+'"><span class="e">'+k[1]+'</span><span class="t"><b>'+k[2]+'</b><small>'+k[3]+'</small></span><span class="ch">›</span></a>';return}
 var onizleme=(k[0]==="imza"||k[0]==="gizli")?'<span class="secim-onizleme">'+esc(L[0][0])+'</span>':"";
 h+='<details class="ac2"><summary><span class="e">'+k[1]+'</span><span class="t"><b>'+k[2]+'</b><small>'+k[3]+'</small>'+onizleme+'</span><span class="ch">›</span></summary><div class="ic">'+L.map(function(r){return'<a class="ys" target="_blank" rel="noopener" href="'+esc(r[2])+'"><div><b>'+esc(r[0])+'</b><small>'+esc(r[1])+'</small></div></a>'}).join("")+'<a class="tm" href="'+k[4]+'">Tümünü gör →</a></div></details>'});
if(cur.gm&&cur.gm.length){h+='<details class="ac2"><summary><span class="e">🎖️</span><span class="t"><b>Vedat Milor Tavsiyeleri</b><small>'+cur.gm.length+' mekan · Vedat Milor listesi</small></span><span class="ch">›</span></summary><div class="ic">'+cur.gm.map(function(g){var u=g[5]?'https://www.google.com/maps?cid='+g[5]:'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(g[0]+' '+g[1]+' '+cur.il);return'<div class="cgr"><a class="cgv" style="margin:0" target="_blank" rel="noopener" href="'+u+'"><b>'+esc(g[0])+'</b><small>'+esc(g[1])+(g[6]?' · ★ '+String(g[6]).replace('.',',')+' · '+g[7]+' yorum':'')+'</small></a> <a class="cgk" style="display:inline" target="_blank" rel="noopener" href="'+g[2]+'">Vedat Milor ›</a></div>'}).join("")+'<div class="cgk">Mekan listesi: Vedat Milor (<a href="https://www.gurmanatlas.com" target="_blank" rel="noopener">gurmanatlas.com</a>). Puan ve yorum sayısı Google Haritalar verisidir.</div></div></details>'}
if(cur.cg&&cur.cg.length){var G=__CGG__,W=cur.cg.filter(function(r){return r[4]&&r[4].length}),nm=W.length;
 var rw=function(r){var v=r[4]&&r[4].length?'<details class="cgn"><summary>Nerede yenir?</summary>'+r[4].map(function(x){return'<a class="cgv" target="_blank" rel="noopener" href="https://www.google.com/maps?cid='+x[1]+'">'+esc(x[0])+'<small>★ '+String(x[2]).replace('.',',')+' · '+x[3]+' yorum</small></a>'}).join("")+'</details>':"";return'<div class="cgr"><b>'+esc(r[1])+'</b><small>'+esc(r[2])+(r[3]?' · '+r[3]:'')+'</small>'+v+'</div>'};
 var lst=function(L){var by={};L.forEach(function(r){(by[r[0]]=by[r[0]]||[]).push(r)});return G.map(function(g,i){var X=by[i];if(!X)return"";return'<div class="cgh">'+esc(g)+' ('+X.length+')</div>'+X.map(rw).join("")}).join("")};
 window.cgT=function(b){var all=b.getAttribute('data-a')!=='1';b.setAttribute('data-a',all?'1':'0');b.textContent=all?'Sadece mekanı olanlar':'Tümünü göster ('+cur.cg.length+')';document.getElementById('cgl').innerHTML=lst(all?cur.cg:W)};
 var ornek=(nm?W:cur.cg)[0];
 h+='<details class="ac2"><summary><span class="e">🏅</span><span class="t"><b>Tescilli Lezzetler</b><small>'+cur.cg.length+' coğrafi işaretli ürün'+(nm?' · '+nm+' tanesinin mekanı var':'')+'</small><span class="secim-onizleme">'+esc(ornek[1])+'</span></span><span class="ch">›</span></summary><div class="ic">'+(nm?'<div id="cgl">'+lst(W)+'</div><button class="cgb" data-a="0" onclick="cgT(this)">Tümünü göster ('+cur.cg.length+')</button>':'<div class="cgk">Bu ilde eşleşen mekan bulunamadı; tüm tescilli ürünler gösteriliyor.</div><div id="cgl">'+lst(cur.cg)+'</div>')+'<div class="cgk">Kaynak: <a href="https://ci.turkpatent.gov.tr/veri-tabani" target="_blank" rel="noopener">TÜRKPATENT Coğrafi İşaretler Veritabanı</a> · Mekanlar: Google Maps</div></div></details>'}
h+='</div><div class="iz g3 d2">'+[["🚶","Yürünebilir Kümeler","kumeler.html?il="+e],["🧬","Lezzet DNA'sı","dna.html?il1="+e]].map(function(k){return'<a href="'+k[2]+'"><u>'+k[0]+'</u><b>'+k[1]+'</b></a>'}).join("")+'</div>';
h+='<div class="alt2"><a href="puanlama.html">ℹ️ Puanlama nasıl yapılıyor?</a> · <a href="gizlilik.html">Gizlilik</a></div><div class="alt3">📡 Local Radar · Google Maps verileri · İlçe sınırları: geoBoundaries (CC BY 4.0) · Mahalle sınırları: © OpenStreetMap katkıcıları (ODbL)<br><a href="https://github.com/cisey/LocalRadar" target="_blank" rel="noopener">Rehberler (GitHub)</a> · <a href="https://github.com/cisey/local-radar" target="_blank" rel="noopener">Program kodu (GitHub)</a></div>';
$("liste").innerHTML=h;mahalleleriBagla()})();
</script>'''%json.dumps(D,ensure_ascii=False,separators=(',',':'))
JS=JS.replace('__CGG__',json.dumps(CGD['g'],ensure_ascii=False))
j0=S.index('<script>\n');j1=S.index('</script>',j0)+9
S=S[:j0]+JS+S[j1:]
gt=gtag_oku()
guvenli_yaz('il.html',S.replace('__GTAG__',gt).replace('__VERI__','{}'))
print('ok',len(D))
