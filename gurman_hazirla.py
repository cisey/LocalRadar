"""Gurmanatlas Turkiye mekanlarini rehber verisiyle eslestirir -> gurman.json
Kullanim: gurmanatlas_ham.json (Gurmanatlas'tan indirilen ham dosya) ayni klasorde olsun; python gurman_hazirla.py
Sadece mekan adi, ilce, koordinat ve Gurmanatlas baglantisi alinir. Meyhane/bar ve alkollu mekanlar alinmaz."""
import re,json,glob,math,os,sys
src=open('ulusal_uret.py',encoding='utf-8').read();exec(src[:src.index('rows=[]')])
HAM=sys.argv[1] if len(sys.argv)>1 else 'gurmanatlas_ham.json'
d=json.load(open(HAM,encoding='utf-8'));f=d['fields'];P=[dict(zip(f,p)) for p in d['points']]
nz=lambda t:re.sub(r'[^a-z0-9]','',C.fold(t))
ALKOLK={'meyhane','bistrobar','gastrobar','bar','pub','sarap'}
def hv(a,b,c,e):
    r=6371000;p=math.pi/180;x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((e-b)*p/2)**2;return 2*r*math.asin(math.sqrt(x))
def tk(s):return {w for w in re.findall(r'[a-z0-9]+',C.fold(s)) if len(w)>2 and w not in('restoran','lokantasi','kebap','cafe','usta','sofrasi')}
def cid(l):
    m=re.search(r'1s0x[0-9a-f]+:0x([0-9a-f]+)',l or '');return str(int(m.group(1),16)) if m else ''
G=[];dis=[]
for p in P:
    if not(35.8<p['lat']<42.2 and 25.5<p['lng']<45):continue
    cats=set(p['categories'].split('|')[::2])
    if cats&ALKOLK or kara(p['title'],'') or p.get('features')and 0:dis.append(p['title']);continue
    parts=[x.strip() for x in p['location'].split(',')]
    G.append(dict(ad=p['title'],ilce=parts[0] if len(parts)>1 else '',il=parts[-1],lat=p['lat'],lng=p['lng'],url=p['url']))
# rehber yerleri
yer={}
for fn in glob.glob('rehberler/*-Tum-Ilceler.html'):
    h=open(fn,encoding='utf-8').read();v=json.JSONDecoder().raw_decode(h[h.find('const V=')+8:])[0]
    for x in v['I']:
        if x.get('e') and x.get('b'):yer.setdefault(nz(os.path.basename(fn).split('-Tum')[0]),[]).append(x)
OUT={};eş=0;eşsiz=[]
for g in G:
    best=None
    for x in yer.get(nz(g['il']),[]) or sum(yer.values(),[]):
        if abs(x['e']-g['lat'])>0.006 or abs(x['b']-g['lng'])>0.008:continue
        m=hv(g['lat'],g['lng'],x['e'],x['b'])
        a,b=tk(g['ad']),tk(C._PUA.sub('',x['n']))
        ov=len(a&b)/max(1,min(len(a),len(b))) if a and b else 0
        # ad birebir ayniysa 600 m'ye, benzerse 150 m'ye kadar kabul
        if (ov>=0.999 and a==b and m<=600) or (m<=150 and (ov>=0.5 or (m<40 and ov>0))):
            sc=ov*100-m/5
            if not best or sc>best[0]:best=(sc,x,m)
    r=[g['ad'],g['ilce'],g['url'],round(g['lat'],5),round(g['lng'],5)]
    if best:
        x=best[1];eş+=1
        try:pp=float(str(x['p']).replace(',','.'))
        except:pp=0
        r+= [cid(x.get('l')),pp,x.get('y') or 0]
    else:eşsiz.append(g['ad']+' ('+g['ilce']+', '+g['il']+')')
    OUT.setdefault(nz(g['il']),[]).append(r)
json.dump(OUT,open('gurman.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('Turkiye mekan',len(G),'eslesen',eş,'eslesmeyen',len(eşsiz));print('alkol/bar diye alinmayan:',dis)
open('gurman_eslesmeyen.txt','w',encoding='utf-8').write('\n'.join(eşsiz))
