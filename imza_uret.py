"""İmza Lezzetler -> imza.html. Repo kökünden: python3 imza_uret.py"""
import re,json,glob,collections,os
src=open('ulusal_uret.py',encoding='utf-8').read();exec(src[:src.index('rows=[]')])
u=open('ustalar_uret.py',encoding='utf-8').read().split('\n')
exec('\n'.join(u[3:5]));exec(u[6])   # GR, DIGER
DISLA={'Tavuk','Kumpir & Waffle','Simit & Poğaça','Kahvaltı'}
GR=[(k,r) for k,r in GR if k not in DISLA]
MIN_TOP,MIN_N,MIN_E=150,6,2.0
PRIOR=100   # küçük illerde rastlantıyı törpülemek için: il, 'PRIOR' yerlik Türkiye ortalaması ile karıştırılır
tot=collections.Counter();gc=collections.defaultdict(collections.Counter);hit_=collections.defaultdict(list)
for f in sorted(glob.glob('rehberler/*-Tum-Ilceler.html')):
    il=os.path.basename(f).replace('-Tum-Ilceler.html','')
    h=open(f,encoding='utf-8').read();v=json.JSONDecoder().raw_decode(h[h.find('const V=')+8:])[0]
    m=re.search(r'<title>([^<·–-]+)',h);a=(m.group(1).strip() if m else il);a=DUZ.get(a,DUZ.get(il,a))
    for x in v['I']:
        if x.get('u') or x.get('S') not in C.POPULER_KATEGORILER or not x.get('l'):continue
        n0=C._PUA.sub('',x['n']).strip();t=C._PUA.sub('',x.get('t') or '')
        if C._zincir_mi(n0) or kara(n0,t) or HARIC.search(C.fold(n0)):continue
        try:p=float(str(x['p']).replace(',','.'))
        except:continue
        y=x.get('y') or 0
        if y<30 or not 0<p<=5:continue
        tot[a]+=1
        fa=C.fold(n0)+' | '+C.fold(t);hit=[k for k,r in GR if r.search(fa)]
        if 'Köfte' in hit and re.search(r'cig\s*kofte',fa):hit.remove('Köfte')
        if len(hit)==1 and not DIGER.search(C.fold(n0)):
            gc[a][hit[0]]+=1;hit_[(a,hit[0])].append(dict(ad=temiz(n0),p=p,y=y,c=x.get('c') or 'Merkez',l=x['l'],k=marka(n0)))
N=sum(tot.values());G=collections.Counter()
for a in gc:G.update(gc[a])
def fmt(x):return str(round(x,1)).replace('.',',')
def mekan(a,k):
    L=hit_[(a,k)]
    for mp,my in ((4.3,100),(4.0,50),(0,0)):
        c=[r for r in L if r['p']>=mp and r['y']>=my]
        if len(c)>=1:break
    c.sort(key=lambda r:-(r['p']*min(1,r['y']/500)+r['y']/1e6));g=set();o=[]
    for r in c:
        if r['k'] in g:continue
        g.add(r['k']);o.append([r['ad'],r['p'],r['y'],r['c'],r['l']])
        if len(o)==3:break
    return o
iller={};yemek=collections.defaultdict(list)
for a in sorted(tot):
    if tot[a]<MIN_TOP:continue
    o=[]
    for k,n in gc[a].items():
        if n<MIN_N or G[k]<40:continue
        q=G[k]/N;e=((n+PRIOR*q)/(tot[a]+PRIOR))/q
        if e>=MIN_E:o.append(dict(k=k,e=round(e,1),n=n,m=mekan(a,k)))
    o.sort(key=lambda d:-d['e']);iller[a]=dict(n=tot[a],i=o[:3])
    for d in o:yemek[d['k']].append(dict(il=a,e=d['e'],n=d['n'],m=d['m'][:1]))
yem={k:sorted(v,key=lambda d:-d['e'])[:10] for k,v in yemek.items()}
veri=json.dumps(dict(iller=iller,yemek=yem),ensure_ascii=False,separators=(',',':'))
S=open('ulusal_sablon.html',encoding='utf-8').read()
S=re.sub(r'<div class="sek">.*?</div>\n','',S,flags=re.S)
S=S.replace("Türkiye'nin En Popüler Yerleri · Local Radar","İmza Lezzetler · Local Radar").replace("🏆 Türkiye'nin En Popüler Yerleri","🍢 İmza Lezzetler")
a=S.index('<div class="fl">');b=S.index('</div>',a)+6
S=S[:a]+'<div class="fl"><button type="button" class="seg on" id="m1">İle göre</button><button type="button" class="seg" id="m2">Yemeğe göre</button></div>\n<div class="fl"><select id="il"></select></div>'+S[b:]
S=S.replace('</style>','.seg{flex:1;background:var(--btn);color:var(--text);border:1px solid var(--line);border-radius:12px;padding:10px;font:inherit;font-size:14px;font-weight:700;cursor:pointer}.seg.on{border-color:var(--accent);color:var(--accent)}.kc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;margin:8px 0}.kc .ti{color:var(--gold);font-size:12px;font-weight:800;letter-spacing:.04em}.kc .bs{font-weight:800;font-size:16px;margin:2px 0}.kc .kt{color:var(--muted);font-size:12.5px}.kc ol{margin:8px 0 0 18px;font-size:13.5px}.kc li{margin:3px 0}.kc li a{color:var(--text);text-decoration:none;font-weight:600}.kc li small{color:var(--muted)}.kc li b{color:var(--gold)}</style>',1)
a=S.index('<div class="not">');b=S.index('</div>',a)+6
S=S[:a]+'''<div class="not"><b>Nasıl hesaplandı?</b><br>Tek İşin Ustaları'ndaki yemek grupları kullanılır (tavuk, kumpir, simit, kahvaltı gibi bölgeye özgü olmayanlar hariç). Her il için o yemeğin ilin yerleri içindeki payı, Türkiye genelindeki payına bölünür; sonuç "ortalamanın kaç katı" olarak yazılır. Bir yemeğin imza sayılması için ilde en az 6 yer ve en az 2 kat olması gerekir; en az 150 yeri taranmış iller değerlendirilir. Gösterilen yerler, puan ve yorum sayısının birlikte değerlendirildiği en iyiler (aynı markadan tek şube). Küçük illerde birkaç yerle fazla yüksek çıkmasın diye oran, Türkiye ortalamasına doğru biraz çekilir; sonuçlar yine de yaklaşıktır. Ayrıntılar: <a href="puanlama.html">Puanlama nasıl çalışır?</a></div>'''+S[b:]
j0=S.index('<script>\n');j1=S.index('</script>',j0)
js=r'''<script>
(function(){var H={iller:{},yemek:{}};try{H=JSON.parse(document.getElementById('veri').textContent)}catch(e){}
var $=function(i){return document.getElementById(i)},mod=1,sel=$('il');
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function f(s){return String(s).toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g,function(c){return{'ç':'c','ğ':'g','ı':'i','ö':'o','ş':'s','ü':'u','â':'a','î':'i','û':'u'}[c]})}
var ILLER=Object.keys(H.iller).sort(function(a,b){return a.localeCompare(b,'tr')}),YEM=Object.keys(H.yemek).sort(function(a,b){return a.localeCompare(b,'tr')});
function p1(x){return Number(x).toFixed(1).replace('.',',')}
function ml(m){return'<li><a href="'+esc(m[4])+'" target="_blank" rel="noopener">'+esc(m[0])+'</a> <b>★ '+p1(m[1])+'</b> <small>'+Number(m[2]).toLocaleString('tr-TR')+' yorum · '+esc(m[3])+'</small></li>'}
function doldur(){var L=mod===1?ILLER:YEM;sel.innerHTML=L.map(function(x){return'<option value="'+esc(x)+'">'+esc(x)+'</option>'}).join('')}
function ciz(){var v=sel.value,h='';
 if(mod===1){var d=H.iller[v];$('ac').textContent=v+': imza yemekleri';
  if(!d||!d.i.length)h='<div class="bos">'+esc(v)+' için belirgin bir imza yemeği çıkmadı (taranan '+(d?d.n:0)+' yer).</div>';
  else h=d.i.map(function(x){return'<div class="kc"><div class="ti">'+esc(v.toLocaleUpperCase('tr-TR'))+'</div><div class="bs">'+esc(x.k)+'</div><div class="kt">Türkiye ortalamasının '+p1(x.e)+' katı · '+x.n+' yer</div><ol>'+x.m.map(ml).join('')+'</ol></div>'}).join('');
  $('say').textContent=d?d.n.toLocaleString('tr-TR')+' yer tarandı':''}
 else{var d2=H.yemek[v]||[];$('ac').textContent=v+' için en güçlü iller';$('say').textContent=d2.length+' il';
  h=d2.map(function(x,i){return'<div class="kc"><div class="ti">'+(i+1)+'. SIRA</div><div class="bs">'+esc(x.il)+'</div><div class="kt">Türkiye ortalamasının '+p1(x.e)+' katı · '+x.n+' yer</div><ol>'+x.m.map(ml).join('')+'</ol></div>'}).join('')}
 $('liste').innerHTML=h;$('df').style.display='none';var sf=$('sf');if(sf)sf.style.display='none';
 try{var u=new URLSearchParams();u.set(mod===1?'il':'yemek',v);history.replaceState(null,'','?'+u)}catch(e){}}
function mode(m){mod=m;$('m1').className='seg'+(m===1?' on':'');$('m2').className='seg'+(m===2?' on':'');doldur();ciz()}
$('m1').onclick=function(){mode(1)};$('m2').onclick=function(){mode(2)};sel.onchange=ciz;
var u=new URLSearchParams(location.search),qi=u.get('il'),qy=u.get('yemek');
if(qy){mode(2);YEM.forEach(function(x){if(f(x)===f(qy))sel.value=x});ciz()}
else{mode(1);var g=qi||'Gaziantep';ILLER.forEach(function(x){if(f(x)===f(g))sel.value=x});ciz()}
})();
'''
S=S[:j0]+js+S[j1:]
T=open('puanlama.html',encoding='utf-8').read();gt=T[T.find('<!-- Google tag'):T.find('<meta charset')]
open('imza.html','w',encoding='utf-8').write(S.replace('__GTAG__',gt).replace('__VERI__',veri))
print(len(iller),'il;',sum(1 for d in iller.values() if d['i']),'ilde imza;',len(yem),'yemek;',round(len(veri)/1024),'KB')
for a in ['Gaziantep','Hatay','Mersin','Konya','Şanlıurfa','Trabzon','Adana','Eskişehir']:
    d=iller.get(a);print(a,[(x['k'],x['e'],x['n'],x['m'][0][0] if x['m'] else '-') for x in d['i']] if d else None)
