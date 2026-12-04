"""Keşfet sayfası -> kesfet.html. Repo kökünden: python3 kesfet_uret.py"""
import re,html,json
G=[('Mekan Bul',[
 ('📍','Yakınımdakiler','Konumuna göre yakındaki iyi yerler, mesafe sırasıyla.','yakinimda.html'),
 ('🛣️','Yol Üstü Lezzet Molası','Şehirlerarası yolculukta güzergâh üstündeki en iyi mola yerleri.','yol.html'),
 ('🚶','Yürünebilir Lezzet Kümeleri','Arabayı bir kez park et, yürüyerek birkaç iyi mekana ulaş.','kumeler.html'),
 ('⭐','İlçesinin Yıldızları','Kendi ilçesini tek başına taşıyan, yola çıkmaya değer yerler.','ilce.html'),
 ('🗺️','Harita','Türkiye il ve ilçe haritası, yakındaki 4,0+ puanlı yerler.','harita.html')]),
('Yemek ve Mekan Listeleri',[
 ('🔎','Türkiye Geneli Arama','Adında "döner" ya da "baklava" geçen yerleri bul, istediğin gibi sırala.','ara.html'),
 ('🏆','Türkiye\'nin En Popüler Yerleri','Türkiye Seçkisi (ilk 100) ve 81 ilin zirvesi.','ulusal.html'),
 ('💎','Gizli Cevherler','Az bilinen ama kendi benzerlerinin çok üstünde puan alan yerler.','gizli.html'),
 ('🍽️','Tek İşin Ustaları','Tek bir yemeğe odaklanmış yerler: çorba, ciğer, künefe, baklava ve 16 yemek daha.','ustalar.html'),
 ('🍢','İmza Lezzetler','Hangi il hangi yemekle öne çıkıyor? İle ya da yemeğe göre bak.','imza.html')]),
('Rakamlarla Türkiye',[
 ('🧬','İllerin Lezzet DNA\'sı','Bir ilin mutfak karakteri; iki ili yan yana karşılaştır.','dna.html'),
 ('🏅','Türkiye\'nin En\'leri','Rekorlar: en çok yorumlu yerler, il ve ilçe rekorları, yemek şampiyonları.','enler.html'),
 ('ℹ️','Puanlama Nasıl Çalışır?','Sıralamaların hesabı, her sayfa için açıklama.','puanlama.html')])]
h=''
for b,L in G:
    h+='<h2 class="kb">'+html.escape(b)+'</h2>\n'
    for e,t,d,u in L:
        h+='<a class="k" href="%s"><div class="no">%s</div><div class="b"><div class="ad">%s</div><div class="alt">%s</div></div><div class="ok">→</div></a>\n'%(u,e,html.escape(t),html.escape(d))
S=open('ulusal_sablon.html',encoding='utf-8').read()
S=re.sub(r'<div class="sek">.*?</div>\n','',S,flags=re.S)
S=S.replace("Türkiye'nin En Popüler Yerleri · Local Radar","Keşfet · Local Radar").replace("🏆 Türkiye'nin En Popüler Yerleri","🧭 Keşfet")
a=S.index('<div class="fl">');b=S.index('</div>',a)+6;S=S[:a]+S[b:]
a=S.index('<div class="not">');b=S.index('</div>',a)+6;S=S[:a]+S[b:]
S=S.replace('</style>','.kb{font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--gold);margin:18px 2px 6px}.k .no{font-size:24px;min-width:36px;text-align:center;color:inherit}</style>',1)
j0=S.index('<script>\n');j1=S.index('</script>',j0)
S=S[:j0]+'<script>\n(function(){var $=function(i){return document.getElementById(i)};$("ac").textContent="Local Radar\'daki tüm sayfalar, ne işe yaradıklarıyla.";$("say").textContent="";["sf","df"].forEach(function(i){var e=$(i);if(e)e.style.display="none"});$("liste").innerHTML=%s})();\n'%json.dumps(h,ensure_ascii=False)+S[j1:]
from ortak import gtag_oku, guvenli_yaz
gt = gtag_oku()
guvenli_yaz('kesfet.html', S.replace('__GTAG__', gt).replace('__VERI__', '{}'))
print('ok',h.count('class="k"'),'sayfa')
