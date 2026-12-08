"""Türkiye geneli arama -> ara.html + ara_veri.json. Repo kökünden: python3 ara_uret.py"""
import re,json,os
from collections import defaultdict
from ortak import C, HARIC, gtag_oku, guvenli_json_yaz, guvenli_yaz, illeri_oku, kara, temiz
MIN_Y,MIN_P=50,4.0
ils=[];ilces=[];kats=[];I={},{},{}
def ix(L,D,v):
    if v not in D:D[v]=len(L);L.append(v)
    return D[v]
A=[]
for il, a, v in illeri_oku():
    for x in v['I']:
        if x.get('u') or x.get('S') not in C.POPULER_KATEGORILER or not x.get('l'):continue
        n0=C._PUA.sub('',x['n']).strip();t=C._PUA.sub('',x.get('t') or '')
        if C._zincir_mi(n0) or kara(n0,t) or HARIC.search(C.fold(n0)):continue
        try:p=float(str(x['p']).replace(',','.'))
        except:continue
        y=x.get('y') or 0
        if not(MIN_P<=p<=5) or y<MIN_Y or not x.get('e'):continue
        pid=re.search(r'19s(ChIJ[\w-]+)',x['l'])
        A.append([temiz(n0),round(p*10),y,ix(ils,I[0],a),ix(ilces,I[1],(x.get('c') or 'Merkez').strip()),ix(kats,I[2],x['S']),pid.group(1) if pid else '',round(x['e']*10000),round(x['b']*10000)])
A.sort(key=lambda r:-r[2])
illerin_kayitlari = defaultdict(list)
for kayit in A:
    illerin_kayitlari[kayit[3]].append(kayit)
os.makedirs('arama_veri', exist_ok=True)
for il_no, kayitlar in illerin_kayitlari.items():
    guvenli_json_yaz(f'arama_veri/{il_no}.json', kayitlar)
guvenli_json_yaz('ara_veri.json', dict(il=ils, ilce=ilces, kat=kats, y=A))
arama_dizini = dict(il=ils, ilce=ilces, kat=kats, C=sum(r[1] for r in A)/(10*max(1,len(A))))
S=open('ulusal_sablon.html',encoding='utf-8').read()
S=re.sub(r'<div class="sek">.*?</div>\n','',S,flags=re.S)
S=S.replace("Türkiye'nin En Popüler Yerleri · Local Radar","Türkiye Geneli Arama · Local Radar").replace("🏆 Türkiye'nin En Popüler Yerleri","🔎 Türkiye Geneli Arama")
a=S.index('<div class="fl">');b=S.index('</div>',a)+6
S=S[:a]+'''<div class="fl"><input id="q" type="search" aria-label="Yemek veya mekân adı" placeholder="Yemek veya mekan adı yaz: döner, baklava, künefe…" autocomplete="off"></div>
<div class="chp" id="chp"></div>
<div class="fl"><select id="il" aria-label="Aranacak il"><option value="">Tüm iller</option></select><select id="kat" aria-label="Yemek kategorisi"><option value="">Tüm kategoriler</option></select></div>
<div class="fl"><select id="srt"><option value="g">Sıralama: Güvenilir Skor</option><option value="y">Sıralama: Yorum sayısı</option><option value="p">Sıralama: Puan</option></select><button type="button" class="geo" id="geo">📍 Yakından uzağa</button></div>'''+S[b:]
S=S.replace('</style>','#q{width:100%;background:var(--sel);color:var(--text);border:1px solid var(--line);border-radius:12px;padding:12px 14px;font:inherit;font-size:15px}.chp{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0 2px}.chp button{background:var(--btn);color:var(--text);border:1px solid var(--line);border-radius:16px;padding:5px 11px;font:inherit;font-size:12.5px;font-weight:600;cursor:pointer}.geo{background:var(--btn);color:var(--text);border:1px solid var(--line);border-radius:12px;padding:0 12px;font-size:13px;font-weight:700;cursor:pointer;white-space:nowrap}</style>',1)
a=S.index('<div class="not">');b=S.index('</div>',a)+6
S=S[:a]+'''<div class="not"><b>Nasıl çalışır?</b><br>Yazdığın kelime, mekan adında aranır (Türkçe harf farkı gözetilmez: "cig" yazınca "çiğ" de bulunur). Kapsam: zincirler, kapanmışlar, alkollü mekanlar ve yemek dışı işletmeler çıkarılmış; puanı en az 4,0 ve yorumu en az 50 olan yerler. Güvenilir Skor, az yorumlu yerin puanını ortalamaya doğru çeker (K = 100). Adında kelime geçmeyen ama o işi yapan yerler (ör. adı "Hacı Usta" olan bir kebapçı) bulunmayabilir. Ayrıntılar: <a href="puanlama.html">Puanlama nasıl çalışır?</a></div>'''+S[b:]
j0=S.index('<script>\n');j1=S.index('</script>',j0)
js=r'''<script>
(function(){
var $=function(i){return document.getElementById(i)},K=100,ADIM=25,N=ADIM,D=__ARAMA_DIZINI__,R=[],pos=null;
var kaynaklar=new Map(), satirlar=[], sorguNo=0;
function kaynak(il){
 if(!kaynaklar.has(il)){
  var yol=il===''?'ara_veri.json':'arama_veri/'+il+'.json';
  kaynaklar.set(il,fetch(yol).then(function(r){
   if(!r.ok)throw new Error('Arama verisi alınamadı');
   return r.json();
  }).then(function(veri){
   var rows=il===''?veri.y:veri;
   return {rows:rows,adlar:rows.map(function(r){return fold(r[0])})};
  }).catch(function(err){
   kaynaklar.delete(il);
   throw err;
  }));
 }
 return kaynaklar.get(il);
}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function fold(s){return String(s).toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g,function(c){return{'ç':'c','ğ':'g','ı':'i','ö':'o','ş':'s','ü':'u','â':'a','î':'i','û':'u'}[c]})}
function km(a,b,c,d){var r=Math.PI/180,x=(d-b)*r*Math.cos((a+c)/2*r),y=(c-a)*r;return 6371*Math.sqrt(x*x+y*y)}
var CH=['Döner','Baklava','Künefe','Çorba','Kokoreç','Lahmacun','Pide','Ciğer','Kebap','Kahvaltı','Mantı','Balık','Katmer','Tantuni','Köfte'];
$('chp').innerHTML=CH.map(function(c){return'<button type="button">'+c+'</button>'}).join('');
$('chp').onclick=function(e){if(e.target.tagName==='BUTTON'){$('q').value=e.target.textContent;N=ADIM;ara()}};
$('ac').textContent='Adında aradığın kelime geçen yerler, tüm Türkiye\'de.';
 $('il').innerHTML='<option value="">Tüm iller</option>'+D.il.map(function(x,i){return[x,i]}).sort(function(a,b){return a[0].localeCompare(b[0],'tr')}).map(function(p){return'<option value="'+p[1]+'">'+esc(p[0])+'</option>'}).join('');
 $('kat').innerHTML='<option value="">Tüm kategoriler</option>'+D.kat.map(function(x,i){return'<option value="'+i+'">'+esc(x)+'</option>'}).join('');
 var u=new URLSearchParams(location.search);if(u.get('q'))$('q').value=u.get('q');
 var il=u.get('il');if(il){var fi=fold(il);D.il.forEach(function(x,i){if(fold(x)===fi)$('il').value=i})}
var ilLink=document.createElement('a');
ilLink.className='back';
document.querySelector('.top .back').after(ilLink);
var tm=null;function gec(){clearTimeout(tm);sorguNo++;tm=setTimeout(function(){N=ADIM;ara()},180)}
$('q').oninput=gec;$('il').onchange=$('kat').onchange=$('srt').onchange=function(){N=ADIM;ara()};
$('df').onclick=function(){N+=ADIM;ciz()};$('sf').style.display='none';
$('geo').onclick=function(){if(pos){pos=null;$('geo').textContent='📍 Yakından uzağa';N=ADIM;ara();return}
 if(!navigator.geolocation){toast('Bu cihazda konum desteklenmiyor.');return}$('geo').textContent='Konum alınıyor…';
 navigator.geolocation.getCurrentPosition(function(p){pos=p.coords;$('geo').textContent='⭐ Skora göre';N=ADIM;ara()},function(){$('geo').textContent='📍 Yakından uzağa';toast('Konum alınamadı. Tarayıcıda konum iznini kontrol et.')},{timeout:10000})};
async function ara(){
 var no=++sorguNo,q=fold($('q').value).trim().split(/\s+/).filter(Boolean),il=$('il').value,kt=$('kat').value,srt=$('srt').value;
 ilLink.style.display=il===''?'none':'';
 if(il!==''){
  ilLink.href='il.html?il='+encodeURIComponent(D.il[il]);
  ilLink.textContent='← '+D.il[il];
 }
 try{var u=new URLSearchParams();if($('q').value.trim())u.set('q',$('q').value.trim());if(il!=='')u.set('il',D.il[il]);history.replaceState(null,'',u.toString()?'?'+u:location.pathname)}catch(e){}
 if(!q.length&&il===''&&kt===''){R=[];$('say').textContent='Bir kelime yaz ya da yukarıdaki yemeklerden birine dokun.';$('liste').innerHTML='';$('df').style.display='none';return}
 if(!kaynaklar.has(il)){
  $('say').textContent='Veri yükleniyor…';$('liste').innerHTML='';$('df').style.display='none';
 }
 var veri;
 try{veri=await kaynak(il)}catch(e){
  if(no===sorguNo){$('say').textContent='Veri yüklenemedi.';var tekrar=document.createElement('button');tekrar.type='button';tekrar.textContent='Tekrar dene';tekrar.onclick=ara;$('liste').replaceChildren(tekrar);$('df').style.display='none'}
  return;
 }
 if(no!==sorguNo)return;
 satirlar=veri.rows;
 R=[];for(var i=0;i<satirlar.length;i++){var r=satirlar[i];if(kt!==''&&r[5]!=kt)continue;var f=veri.adlar[i],ok=true;for(var k=0;k<q.length;k++){if(f.indexOf(q[k])<0){ok=false;break}}if(ok)R.push(i)}
 R.forEach(function(i){var r=satirlar[i],p=r[1]/10;r.g=(r[2]*p+K*D.C)/(r[2]+K);if(pos)r.km=km(pos.latitude,pos.longitude,r[7]/1e4,r[8]/1e4)});
 if(pos)R.sort(function(a,b){return satirlar[a].km-satirlar[b].km});
 else if(srt==='y')R.sort(function(a,b){return satirlar[b][2]-satirlar[a][2]});
 else if(srt==='p')R.sort(function(a,b){return satirlar[b][1]-satirlar[a][1]||satirlar[b][2]-satirlar[a][2]});
 else R.sort(function(a,b){return satirlar[b].g-satirlar[a].g});
 ciz()}
function ciz(){var t=R.length;$('say').textContent=t?(t.toLocaleString('tr-TR')+' yer bulundu'):'Sonuç bulunamadı';
 $('liste').innerHTML=R.slice(0,N).map(function(i,n){var r=satirlar[i],h=r[6]?'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(r[0]+' '+D.ilce[r[4]]+' '+D.il[r[3]])+'&query_place_id='+r[6]:'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(r[0]+' '+D.ilce[r[4]]+' '+D.il[r[3]]);
  return'<a class="k" href="'+esc(h)+'" target="_blank" rel="noopener"><div class="no">'+(n+1)+'</div><div class="b"><div class="ad">'+esc(r[0])+'</div><div class="alt">'+esc(D.il[r[3]])+' / '+esc(D.ilce[r[4]])+' · '+esc(D.kat[r[5]])+'</div><div class="pu"><b>★ '+(r[1]/10).toFixed(1).replace('.',',')+'</b> · '+r[2].toLocaleString('tr-TR')+' yorum'+(pos&&r.km!=null?' <span class="et">'+Math.round(r.km)+' km</span>':'')+'</div></div><div class="ok">↗</div></a>'}).join('');
 var kalan=t-N;if(kalan>0){$('df').style.display='block';$('df').textContent='Daha fazla göster ('+kalan.toLocaleString('tr-TR')+' kaldı)'}else $('df').style.display='none'}
ara();
})();
'''
S=S[:j0]+js.replace('__ARAMA_DIZINI__',json.dumps(arama_dizini,ensure_ascii=False).replace('</','<\\/'))+S[j1:]
gt=gtag_oku()
guvenli_yaz('ara.html',S.replace('__GTAG__',gt).replace('__VERI__','{}'))
print(len(A),'yer;',round(os.path.getsize('ara_veri.json')/1e6,1),'MB')
