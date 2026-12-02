"""Mahalle sayfası -> mahalle.html + mahalle/<il>.json  (mahalle.html?il=Gaziantep)
Gerekenler: ulusal_uret.py, rehberler/ ve mahalle_esle.py'nin ürettiği mahalle_esle.json
Kullanım (repo klasöründe):  python mahalle_uret.py"""
import re,json,glob,collections,os,sys
src=open('ulusal_uret.py',encoding='utf-8').read();exec(src[:src.index('rows=[]')])
ESLE=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'mahalle_esle.json',encoding='utf-8'))
W=50
def cid(l):
    m=re.search(r'1s(0x[0-9a-f]+:0x[0-9a-f]+)',l or '');return m.group(1) if m else None
def mtemiz(n):return re.sub(r'\s+(mahallesi|mahalle|mah\.?)$','',n.strip(),flags=re.I).strip() or n
kats=['Diğer'];kidx={'Diğer':0}
os.makedirs('mahalle',exist_ok=True)
iller=[]
for f in sorted(glob.glob('rehberler/*-Tum-Ilceler.html')):
    il=os.path.basename(f).replace('-Tum-Ilceler.html','')
    h=open(f,encoding='utf-8').read();v=json.JSONDecoder().raw_decode(h[h.find('const V=')+8:])[0]
    m=re.search(r'<title>([^<·–-]+)',h);a=(m.group(1).strip() if m else il);adi=DUZ.get(a,DUZ.get(il,a))
    G=collections.defaultdict(lambda:collections.defaultdict(list))
    for x in v['I']:
        if x.get('u'):continue
        k=cid(x.get('l'));e=ESLE.get(k) if k else None
        if not e:continue
        n0=C._PUA.sub('',x['n']).strip();t=C._PUA.sub('',x.get('t') or '')
        if kara(n0,t):continue
        try:p=float(str(x['p']).replace(',','.'))
        except:p=0.0
        if not(0<p<=5):p=0.0
        y=x.get('y') or 0
        s_=x.get('S') or 'Diğer'
        if s_ not in kidx:kidx[s_]=len(kats);kats.append(s_)
        ic=(x.get('c') or '').strip()
        if not ic:continue
        G[ic][mtemiz(e[0])].append(((y/(y+W)*p+W/(y+W)*4.0) if p else -1,temiz(n0),p,y,kidx[s_],int(k.split(':')[1],16)))
    out={}
    for ic,M in G.items():
        L=[]
        for mn,P in M.items():
            P.sort(key=lambda r:-r[0]);sec=[[r[1],r[2],r[3],r[4],str(r[5])] for r in P]
            L.append([mn,len(P),sec])
        L.sort(key=lambda z:(-z[1],z[0]));out[ic]=L
    if not out:continue
    json.dump({'k':kats,'i':out},open('mahalle/%s.json'%il,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    iller.append(dict(f=il,il=adi,n=sum(len(L) for L in out.values())))
iller.sort(key=lambda d:d['il'].replace('İ','I').lower())
S=open('ulusal_sablon.html',encoding='utf-8').read()
S=re.sub(r'<div class="sek">.*?</div>\n','',S,flags=re.S)
S=S.replace("Türkiye'nin En Popüler Yerleri · Local Radar","Mahalleler · Local Radar").replace("🏆 Türkiye'nin En Popüler Yerleri","🏘️ Mahalleler")
a=S.index('<div class="fl">');b=S.index('</div>',a)+6;S=S[:a]+'<div class="fl" id="mahf"><select id="ilsec"></select><select id="ilcesec" style="margin-top:8px"></select><input id="mara" type="search" placeholder="Mahalle ara…" style="margin-top:8px"></div>'+S[b:]
a=S.index('<div class="not">');b=S.index('</div>',a)+6;S=S[:a]+S[b:]
CSS='''#mahf{display:block}#mahf select,#mahf input{width:100%;flex:none}#mara{background:var(--sel);color:var(--text);border:1px solid var(--line);border-radius:12px;padding:11px 12px;font:inherit;font-size:15px}
details.mh{background:var(--card);border:1px solid var(--line);border-radius:14px;margin-bottom:8px;overflow:hidden}details.mh summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:10px;padding:12px 14px}details.mh summary::-webkit-details-marker{display:none}
details.mh summary b{flex:1;font-size:15px}details.mh summary i{font-style:normal;font-size:12px;color:var(--muted);background:var(--tint);border-radius:99px;padding:2px 9px}details.mh summary:after{content:"›";color:var(--muted);font-size:20px;transition:.2s}details.mh[open] summary:after{transform:rotate(90deg)}
.mi{padding:0 10px 10px}.ys{display:block;background:var(--tint);border:1px solid var(--line);border-radius:11px;padding:9px 11px;margin-top:6px;text-decoration:none;color:inherit}.ys b{display:block;font-size:14px}.ys small{color:var(--muted);font-size:12px}
.dh{display:block;width:100%;margin:6px 0 4px;background:var(--btn);color:var(--text);border:1px solid var(--line);border-radius:12px;padding:11px;font:inherit;font-weight:700;cursor:pointer}
.alt2{text-align:center;font-size:12.5px;color:var(--muted);margin-top:18px;line-height:1.7}.alt2 a{color:var(--accent);text-decoration:none}.bos{padding:18px;color:var(--muted);text-align:center}'''
S=S.replace('</style>',CSS+'</style>',1)
JS='''<script>
(function(){var D=__D__,$=function(i){return document.getElementById(i)};
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function fold(s){return String(s).replace(/İ/g,"i").replace(/I/g,"ı").toLowerCase().replace(/ı/g,"i").replace(/ş/g,"s").replace(/ğ/g,"g").replace(/ü/g,"u").replace(/ö/g,"o").replace(/ç/g,"c")}
function tr(x){return String(x).replace(/\\B(?=(\\d{3})+(?!\\d))/g,".")}
var P=new URLSearchParams(location.search),qi=P.get("il")||"",qd=P.get("ilce")||"",cur=D.filter(function(x){return x.il==qi||x.f==qi})[0];
var s=$("ilsec");s.innerHTML='<option value="">İl seç…</option>'+D.map(function(x){return'<option value="'+esc(x.il)+'"'+(cur&&cur.il==x.il?" selected":"")+'>'+esc(x.il)+'</option>'}).join("");
s.onchange=function(){if(s.value)location.href="mahalle.html?il="+encodeURIComponent(s.value)};
$("say").textContent="";["sf","df"].forEach(function(i){var e=$(i);if(e)e.style.display="none"});
var FOOT='<div class="alt2"><a href="puanlama.html">ℹ️ Puanlama nasıl yapılıyor?</a><br>📡 Local Radar · Google Maps verileri · Mahalle sınırları: © OpenStreetMap katkıcıları (ODbL)</div>';
if(!cur){$("ilcesec").style.display=$("mara").style.display="none";$("ac").textContent="Bir il seç, ilçelerindeki mahalleleri ve her mahallenin en iyi yerlerini gör.";$("liste").innerHTML=FOOT;return}
document.title=cur.il+" Mahalleleri · Local Radar";document.querySelector("h1").textContent="🏘️ "+cur.il+" Mahalleleri";
$("ac").textContent="Mahallede bulunan bütün yerler, Güvenilir Skora göre sıralı";$("liste").innerHTML='<div class="bos">Yükleniyor…</div>';
fetch("mahalle/"+encodeURIComponent(cur.f)+".json").then(function(r){return r.json()}).then(function(V){
 var ils=Object.keys(V.i).sort(function(a,b){return fold(a)<fold(b)?-1:1}),sec=$("ilcesec");
 var en=ils.slice().sort(function(a,b){return V.i[b].length-V.i[a].length})[0];
 if(!qd||!V.i[qd])qd=en;
 sec.innerHTML=ils.map(function(n){return'<option value="'+esc(n)+'"'+(n==qd?" selected":"")+'>'+esc(n)+' ('+V.i[n].length+' mahalle)</option>'}).join("");
 var lim=40;
 function ciz(){var q=fold($("mara").value.trim()),L=V.i[sec.value].filter(function(z){return!q||fold(z[0]).indexOf(q)>=0});
  var h='';L.slice(0,lim).forEach(function(z){h+='<details class="mh" data-i="'+V.i[sec.value].indexOf(z)+'"><summary><b>'+esc(z[0])+'</b><i>'+z[1]+' yer</i></summary><div class="mi"></div></details>'});
  if(L.length>lim)h+='<button class="dh" id="dah">Daha fazla göster ('+(L.length-lim)+')</button>';
  if(!L.length)h='<div class="bos">Bu aramaya uygun mahalle yok.</div>';
  $("liste").innerHTML=h+FOOT;Array.prototype.forEach.call(document.querySelectorAll("details.mh"),function(dt){dt.ontoggle=function(){var b=dt.querySelector(".mi");if(!dt.open||b.firstChild)return;var z=V.i[sec.value][+dt.getAttribute("data-i")];b.innerHTML=z[2].map(function(r){return'<a class="ys" target="_blank" rel="noopener" href="https://www.google.com/maps?cid='+r[4]+'"><b>'+esc(r[0])+'</b><small>'+esc(V.k[r[3]])+(r[1]?' · ★ '+String(r[1]).replace(".",",")+' · '+tr(r[2])+' yorum':' · puan yok')+'</small></a>'}).join("")}});var d=$("dah");if(d)d.onclick=function(){lim+=40;ciz()}}
 sec.onchange=function(){lim=40;ciz()};$("mara").oninput=function(){lim=40;ciz()};ciz();
}).catch(function(){$("liste").innerHTML='<div class="bos">Mahalle verisi yüklenemedi.</div>'+FOOT});
})();
</script>'''.replace('__D__',json.dumps(iller,ensure_ascii=False,separators=(',',':')))
j0=S.index('<script>\n');j1=S.index('</script>',j0)+9
S=S[:j0]+JS+S[j1:]
T=open('puanlama.html',encoding='utf-8').read();gt=T[T.find('<!-- Google tag'):T.find('<meta charset')]
open('mahalle.html','w',encoding='utf-8').write(S.replace('__GTAG__',gt).replace('__VERI__','{}'))
print('ok',len(iller),'il')
