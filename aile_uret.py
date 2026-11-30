"""Aile Sofraları -> aile.html. ulusal_uret.py'nin veri yükleme/temizleme kısmını yeniden kullanır. Repo kökünden: python3 aile_uret.py"""
import re,json,collections,statistics
src=open('ulusal_uret.py',encoding='utf-8').read();exec(src[:src.index('TR=max(')])
K,MIN_P,MIN_Y,IL_ADET=150,4.2,100,15
AILE=re.compile(r'(?<![a-z])(aile|sofra|sofrasi|bahce|bahcesi|salon|salonu)(?![a-z])')
by=collections.defaultdict(list)
for r in rows:by[r['il']].append(r)
out=[];ic=collections.Counter();kc=collections.Counter();aday=0
for il,L in by.items():
    iyi=[r['p'] for r in L if r['y']>=50]
    if len(L)<50 or len(iyi)<10:continue
    ort=sum(iyi)/len(iyi);br=set();L2=[]
    for r in L:
        if r['p']<MIN_P or r['y']<MIN_Y or r['p']>5:continue
        if not AILE.search(C.fold(r['n'])):continue
        L2.append(((r['y']*r['p']+K*ort)/(r['y']+K),r))
    aday+=len(L2);L2.sort(key=lambda t:-t[0])
    for g,r in L2:
        if r['k'] in br:continue
        br.add(r['k']);a_=ad[r['il']]
        out.append(dict(ad=r['n'],il=a_,ilce=r['c'] or 'Merkez',e=r.get('e'),b=r.get('b'),kat=r['S'],puan=r['p'],yorum=r['y'],link=r['l'],etiket='Skor %s'%('%.2f'%g).replace('.',','),_g=g))
        ic[a_]+=1;kc[r['S']]+=1
        if ic[a_]>=IL_ADET:break
out.sort(key=lambda d:-d['_g'])
for d in out:d.pop('_g')
veri=json.dumps(dict(secki=out,zirve=[]),ensure_ascii=False,separators=(',',':'))
S=open('ulusal_sablon.html',encoding='utf-8').read()
S=re.sub(r'<div class="sek">.*?</div>\n','',S,flags=re.S)
S=S.replace('</style>','.geo{background:var(--btn);color:var(--text);border:1px solid var(--line);border-radius:12px;padding:0 12px;font-size:13px;font-weight:700;cursor:pointer;white-space:nowrap}</style>',1)
S=S.replace('<div class="fl"><select id="il"></select><select id="kat"></select></div>','<div class="fl"><select id="il"></select><select id="kat"></select><button type="button" class="geo" id="geo">📍 Yakından uzağa</button></div>')
S=S.replace("var S='secki',","""var __g=false;function __km(a,b,c,d){var r=Math.PI/180,x=(d-b)*r*Math.cos((a+c)/2*r),y=(c-a)*r;return 6371*Math.sqrt(x*x+y*y)}
function __geo(cb){var g=$('geo');if(__g){__g=false;window.__pos=null;g.textContent='📍 Yakından uzağa';cb();return}
 if(!navigator.geolocation){toast('Bu cihazda konum desteklenmiyor.');return}g.textContent='Konum alınıyor…';
 navigator.geolocation.getCurrentPosition(function(p){window.__pos=p.coords;__g=true;g.textContent='⭐ Puana göre';cb()},function(){g.textContent='📍 Yakından uzağa';toast('Konum alınamadı. Tarayıcıda konum iznini kontrol et.')},{timeout:10000})}
function __sirala(l){if(!window.__pos)return l;l=l.slice();l.forEach(function(m){m.km=m.e!=null?__km(window.__pos.latitude,window.__pos.longitude,m.e,m.b):1e9});return l.sort(function(a,b){return a.km-b.km})}
var __KM=function(m){return window.__pos&&m.km<1e8?'<span class="et">'+Math.round(m.km)+' km</span> ':''};
var S='secki',""",1)
S=S.replace("var l=k.filter(function(m){return(!i||m.il===i)&&(!c||m.kat===c)});","var l=__sirala(k.filter(function(m){return(!i||m.il===i)&&(!c||m.kat===c)}));")
S=S.replace("' yorum '+(m.etiket?","' yorum '+__KM(m)+(m.etiket?")
S=S.replace("$('df').onclick=function(){N+=ADIM;ciz()};","$('df').onclick=function(){N+=ADIM;ciz()};$('geo').onclick=function(){__geo(function(){N=ADIM;ciz()})};")
S=S.replace("$('t1').onclick=function(){sek('secki')};$('t2').onclick=function(){sek('zirve')};","")
S=S.replace("$('t1').classList.toggle('a',x==='secki');$('t2').classList.toggle('a',x==='zirve');","")
S=re.sub(r"\$\('ac'\)\.textContent=x==='secki'\?'[^']*':'[^']*';","$('ac').textContent='Adında aile, sofra, bahçe ya da salon geçen, kalabalık sofralara uygun görünen ve iyi puanlı yerler.';",S)
S=S.replace("Türkiye'nin En Popüler Yerleri · Local Radar","Aile Sofraları · Local Radar").replace("🏆 Türkiye'nin En Popüler Yerleri","👨‍👩‍👧 Aile Sofraları")
a=S.index('<div class="not">');b=S.index('</div>',a)+6
S=S[:a]+'''<div class="not"><b>Nasıl seçildi?</b><br>Zincirler, kapanmış yerler, alkollü mekanlar ve yemek dışı işletmeler baştan çıkarılır. Mekan adında "aile", "sofra", "bahçe" ya da "salon" geçen, puanı en az 4,2 ve yorumu en az 100 olan yerler değerlendirilir; bunlar ailece ya da kalabalık gidilecek yerler olarak tahmin edilir. Bu bir tahmindir: mekanın gerçekten çocuk dostu ya da geniş olduğunu bilmiyoruz. Her ilde en iyi 15 yer, Güvenilir Skor'a göre sıralanır (az yorumlu yerin puanı ortalamaya doğru çekilir, K = 150). Ayrıntılar: <a href="puanlama.html">Puanlama nasıl çalışır?</a></div>'''+S[b:]
T=open('puanlama.html',encoding='utf-8').read();gt=T[T.find('<!-- Google tag'):T.find('<meta charset')]
open('aile.html','w',encoding='utf-8').write(S.replace('__GTAG__',gt).replace('__VERI__',veri))
print(aday,'aday;',len(out),'liste;',len(ic),'il')
for i,x in enumerate(out[:12],1):print(i,x['ad'],'|',x['il'],'|',x['puan'],x['yorum'],x['kat'],x['etiket'])
print(kc.most_common(5))
