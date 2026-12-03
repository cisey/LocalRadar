"""Türkiye'nin En Popüler 100 Yeri -> ulusal.html (2 sekme: Türkiye Seçkisi + 81 İlin Zirvesi).
Çalıştır (repo kökünden): python3 ulusal_uret.py"""
import collections
import json
import math

from ortak import (
    BUY,
    C,
    KOTA_BUY,
    KOTA_DIGER,
    KOTA_KAT,
    MIN_P,
    MIN_Y,
    PLAKA,
    TOPLAM,
    YEDEK_Y,
    gtag_oku,
    guvenli_yaz,
    temiz_satirlari_yukle,
)

rows, ilmax, ad, elenen = temiz_satirlari_yukle()
TR=max(ilmax.values());Cm=sum(r['p'] for r in rows)/len(rows)
for r in rows:
    r['G']=(r['y']*r['p']+250*Cm)/(r['y']+250)
    rel=lambda m:min(1,math.log(r['y']+1)/math.log(m+1))
    r['sk']=(0.6*rel(ilmax[r['il']])+0.4*rel(TR))*(r['G']-3.5)
ok=sorted([r for r in rows if MIN_P<=r['p']<=5 and r['y']>=MIN_Y],key=lambda r:-r['sk'])
out=[];ic=collections.Counter();kc=collections.Counter();br=set()
for r in ok:
    if ic[ad[r['il']]]>=(KOTA_BUY if ad[r['il']] in BUY else KOTA_DIGER) or kc[r['S']]>=KOTA_KAT or r['k'] in br:continue
    out.append(r);ic[ad[r['il']]]+=1;kc[r['S']]+=1;br.add(r['k'])
    if len(out)==TOPLAM:break
def o(r,et=''):
    return dict(ad=r['n'],il=ad[r['il']],ilce=r['c'] or 'Merkez',kat=r['S'],puan=r['p'],yorum=r['y'],link=r['l'],etiket=et)
secki=[o(r) for r in out]
zirve=[]
for il in sorted(ilmax,key=lambda a:ad[a].replace('İ','I').lower()):
    L=[r for r in rows if r['il']==il];n=len(L)
    for (mp,my,ek) in ((MIN_P,MIN_Y,''),(MIN_P,YEDEK_Y,' · 80+ yorum'),(4.0,30,' · az yorumlu')):
        c=[r for r in L if r['p']>=mp and r['y']>=my]
        if c:break
    else:c=L;ek=' · az yorumlu'
    z=o(max(c,key=lambda r:r['sk']),'{:,} yerden #1'.format(n).replace(',','.')+ek);z['plaka']=PLAKA.get(C.fold(ad[il]),'');zirve.append(z)
veri=json.dumps(dict(secki=secki,zirve=zirve),ensure_ascii=False,separators=(',',':'))
gt=gtag_oku()
S=open('ulusal_sablon.html',encoding='utf-8').read()
guvenli_yaz('ulusal.html',S.replace('__GTAG__',gt).replace('__VERI__',veri))
guvenli_yaz('ulusal_elenenler.txt','\n'.join(sorted(set(elenen))))
print(len(secki),'seçki',len(ic),'il;',len(zirve),'il zirve;',len(elenen),'kara listeye takılan aday')
print(collections.Counter(z['etiket'] for z in zirve))
print([ (s['ad'],s['il']) for s in secki[:10]])
