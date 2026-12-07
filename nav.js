(function () {
  var path = location.pathname || '';
  var alt = /\/(rehberler|populer)\//i.test(path);
  var P = alt ? '../' : '';
  var sayfa = path.split('/').pop() || 'index.html';
  var isHome = !alt && (sayfa === '' || sayfa === 'index.html');
  var isAra = !alt && sayfa === 'ara.html';

  // --- Ortak CSS (menü çekmecesi, üst düğmeler, yukarı çık) ---
  var css = [
    '.lr-nav-btn{font:inherit;font-size:13px;font-weight:700;color:var(--text,var(--text-main,#f8fafc));background:var(--card,rgba(255,255,255,.06));border:1px solid var(--line,var(--card-border,rgba(255,255,255,.12)));border-radius:999px;padding:6px 11px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:4px;white-space:nowrap;line-height:1.25}',
    '.lr-nav-btn:hover{border-color:var(--accent,#38bdf8)}',
    'html[data-tema="light"] .lr-nav-btn{background:rgba(15,23,42,.05);color:#111827;border-color:rgba(15,23,42,.14)}',
    '#lrPerde{position:fixed;inset:0;background:rgba(0,0,0,.55);opacity:0;pointer-events:none;transition:opacity .2s;z-index:998}',
    '#lrCek{position:fixed;top:0;bottom:0;left:0;width:82%;max-width:310px;background:#0f172a;color:#f8fafc;transform:translateX(-102%);transition:transform .22s;z-index:999;overflow-y:auto;padding:16px 14px 32px;box-shadow:4px 0 24px rgba(0,0,0,.5);font-family:"Plus Jakarta Sans",system-ui,-apple-system,sans-serif}',
    'html[data-tema="light"] #lrCek{background:#fff;color:#111827;box-shadow:4px 0 24px rgba(15,23,42,.18)}',
    'body.lr-macik #lrPerde{opacity:1;pointer-events:auto}',
    'body.lr-macik #lrCek{transform:none}',
    '#lrCek h3{margin:0 0 8px;font-size:17px;display:flex;align-items:center;justify-content:space-between}',
    '#lrCek h4{margin:14px 4px 4px;font-size:11.5px;letter-spacing:.07em;text-transform:uppercase;color:#f59e0b}',
    '#lrCek a{display:block;padding:9px 10px;border-radius:10px;text-decoration:none;color:inherit;font-size:14.5px;font-weight:600}',
    '#lrCek a:hover,#lrCek a.aktif{background:rgba(56,189,248,.14);color:#38bdf8}',
    'html[data-tema="light"] #lrCek a:hover,html[data-tema="light"] #lrCek a.aktif{background:rgba(3,105,161,.1);color:#0369a1}',
    '#lrYukari{position:fixed;right:16px;bottom:20px;width:44px;height:44px;border-radius:50%;border:1px solid rgba(56,189,248,.45);background:rgba(15,23,42,.92);color:#38bdf8;font-size:19px;font-weight:800;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.4);opacity:0;pointer-events:none;transform:translateY(12px);transition:opacity .2s,transform .2s;z-index:900;display:grid;place-items:center}',
    'html[data-tema="light"] #lrYukari{background:rgba(255,255,255,.95);color:#0369a1;border-color:rgba(3,105,161,.35);box-shadow:0 6px 18px rgba(15,23,42,.16)}',
    '#lrYukari.goster{opacity:1;pointer-events:auto;transform:none}'
  ].join('\n');
  var st = document.createElement('style');
  st.textContent = css;
  document.head.appendChild(st);

  // --- 1) Ortak Menü Çekmecesi (ana sayfa dışındaki tüm sayfalarda) ---
  if (!document.getElementById('mcek')) {
    var perde = document.createElement('div');
    perde.id = 'lrPerde';
    var cek = document.createElement('nav');
    cek.id = 'lrCek';
    cek.setAttribute('aria-label', 'Site menüsü');

    var linkler = [
      ['🏠 Ana Sayfa', P + 'index.html', 'index.html'],
      ['✨ Keşfet · Tüm Sayfalar', P + 'kesfet.html', 'kesfet.html'],
      ['H', 'Mekan Bul'],
      ['📍 Yakınımdakiler', P + 'yakinimda.html?mod=konum', 'yakinimda.html'],
      ['🛣️ Yol Üstü Lezzet Molası', P + 'yol.html', 'yol.html'],
      ['🚶 Yürünebilir Kümeler', P + 'kumeler.html', 'kumeler.html'],
      ['⭐ İlçesinin Yıldızları', P + 'ilce.html', 'ilce.html'],
      ['🗺️ Harita', P + 'harita.html', 'harita.html'],
      ['H', 'Listeler'],
      ['🔎 Türkiye Geneli Arama', P + 'ara.html', 'ara.html'],
      ['🏆 En Popülerler', P + 'ulusal.html', 'ulusal.html'],
      ['💎 Gizli Cevherler', P + 'gizli.html', 'gizli.html'],
      ['🍽️ Tek İşin Ustaları', P + 'ustalar.html', 'ustalar.html'],
      ['🍢 İmza Lezzetler', P + 'imza.html', 'imza.html'],
      ['H', 'Rakamlarla Türkiye'],
      ['🧬 Lezzet DNA\'sı', P + 'dna.html', 'dna.html'],
      ['🏅 Türkiye\'nin En\'leri', P + 'enler.html', 'enler.html'],
      ['🏘️ Mahalleler', P + 'mahalle.html', 'mahalle.html'],
      ['ℹ️ Puanlama', P + 'puanlama.html', 'puanlama.html'],
      ['🔒 Gizlilik', P + 'gizlilik.html', 'gizlilik.html']
    ];

    var ic = '<h3>🧭 Local Radar<button type="button" id="lrKapat" aria-label="Menüyü kapat" style="background:none;border:0;color:inherit;font-size:26px;line-height:1;padding:2px 8px;cursor:pointer">×</button></h3>';
    for (var i = 0; i < linkler.length; i++) {
      var r = linkler[i];
      if (r[0] === 'H') {
        ic += '<h4>' + r[1] + '</h4>';
      } else {
        var cls = (!alt && r[2] === sayfa) ? ' class="aktif"' : '';
        ic += '<a href="' + r[1] + '"' + cls + '>' + r[0] + '</a>';
      }
    }
    cek.innerHTML = ic;
    document.body.appendChild(perde);
    document.body.appendChild(cek);

    var kapat = function () { document.body.classList.remove('lr-macik'); };
    perde.onclick = kapat;
    cek.querySelector('#lrKapat').onclick = kapat;
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') kapat(); });
    cek.addEventListener('click', function (e) { if (e.target.tagName === 'A') kapat(); });

    var sx = null, dx = 0;
    cek.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; dx = 0; cek.style.transition = 'none'; }, { passive: true });
    cek.addEventListener('touchmove', function (e) { if (sx === null) return; dx = Math.min(0, e.touches[0].clientX - sx); cek.style.transform = 'translateX(' + dx + 'px)'; }, { passive: true });
    cek.addEventListener('touchend', function () { if (sx === null) return; cek.style.transition = ''; cek.style.transform = ''; if (dx < -60) kapat(); sx = null; });

    // Üst çubuğu bul ve ☰ + 🔎 düğmelerini yerleştir
    var hedefBar = document.querySelector('.top, .ust-sol, .ust-bar');
    var menuBtn = document.createElement('button');
    menuBtn.type = 'button';
    menuBtn.className = 'lr-nav-btn';
    menuBtn.textContent = '☰';
    menuBtn.setAttribute('aria-label', 'Menüyü aç');
    menuBtn.onclick = function () { document.body.classList.add('lr-macik'); };

    var araBtn = null;
    if (!isAra && !isHome) {
      araBtn = document.createElement('a');
      araBtn.className = 'lr-nav-btn';
      araBtn.href = P + 'ara.html';
      araBtn.textContent = '🔎';
      araBtn.setAttribute('aria-label', 'Türkiye geneli arama');
      araBtn.title = 'Türkiye geneli arama';
    }

    if (hedefBar) {
      hedefBar.insertBefore(menuBtn, hedefBar.firstChild);
      if (araBtn) hedefBar.appendChild(araBtn);
    } else {
      var geri = document.querySelector('header a.geri, a.geri, a.back');
      if (geri && geri.parentNode) {
        geri.parentNode.insertBefore(menuBtn, geri);
        menuBtn.style.marginRight = '6px';
        if (araBtn) {
          var tema = geri.parentNode.querySelector('.tema-btn, #temaBtn');
          if (tema) tema.insertAdjacentElement('afterend', araBtn);
          else geri.insertAdjacentElement('afterend', araBtn);
          araBtn.style.marginLeft = '6px';
        }
      }
    }
  }

  // --- 2) Yukarı Çık (↑) Düğmesi ---
  var yukari = document.createElement('button');
  yukari.type = 'button';
  yukari.id = 'lrYukari';
  yukari.textContent = '↑';
  yukari.setAttribute('aria-label', 'Yukarı çık');
  yukari.title = 'Yukarı çık';
  yukari.onclick = function () { window.scrollTo({ top: 0, behavior: 'smooth' }); };
  document.body.appendChild(yukari);
  var yTimer = null;
  window.addEventListener('scroll', function () {
    if (yTimer) return;
    yTimer = setTimeout(function () {
      yTimer = null;
      yukari.classList.toggle('goster', window.scrollY > 520);
    }, 100);
  }, { passive: true });

  // --- 3) Son Gezilen Rehberleri Kaydet (localStorage.lr_son) ---
  try {
    var relUrl = null, etiket = null, ikon = '📖';
    if (alt && /\/rehberler\/([^\/]+\.html)$/i.test(path)) {
      relUrl = 'rehberler/' + RegExp.$1;
      etiket = (document.title || '').split('·')[0].trim();
      ikon = /-Tum-Ilceler\.html$/i.test(relUrl) ? '📚' : '📍';
    } else if (alt && /\/populer\/([^\/]+\.html)$/i.test(path)) {
      relUrl = 'populer/' + RegExp.$1;
      etiket = (document.title || '').replace(/\s*ne yenir.*$/i, '').trim() + ' · Neler yenir?';
      ikon = '🍽️';
    } else if (!alt && sayfa === 'il.html') {
      var qIl = new URLSearchParams(location.search).get('il');
      if (qIl) {
        relUrl = 'il.html?il=' + encodeURIComponent(qIl);
        etiket = qIl;
        ikon = '🏛️';
      }
    }
    if (relUrl && etiket) {
      var mevcut = JSON.parse(localStorage.getItem('lr_son') || '[]');
      if (!Array.isArray(mevcut)) mevcut = [];
      mevcut = mevcut.filter(function (x) { return x && x.u !== relUrl; });
      mevcut.unshift({ a: etiket, u: relUrl, i: ikon });
      localStorage.setItem('lr_son', JSON.stringify(mevcut.slice(0, 5)));
    }
  } catch (e) {}

  // --- 4) Ana Sayfada "Son Baktıkların" Şeridini Çiz ---
  var sonKutu = document.getElementById('sonBaktiklarin');
  if (sonKutu) {
    try {
      var liste = JSON.parse(localStorage.getItem('lr_son') || '[]');
      if (Array.isArray(liste) && liste.length) {
        var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
        sonKutu.style.display = '';
        sonKutu.innerHTML =
          '<div class="kbaslik" style="display:flex;justify-content:space-between;align-items:center">' +
          '<span>🕒 Son baktıkların</span>' +
          '<button type="button" id="sonTemizle" style="background:none;border:0;color:var(--text-muted);font:inherit;font-size:11px;font-weight:600;cursor:pointer;text-transform:none;letter-spacing:0">Temizle</button>' +
          '</div>' +
          '<div class="chips">' +
          liste.map(function (x) { return '<a href="' + esc(x.u) + '">' + esc(x.i || '📍') + ' ' + esc(x.a) + '</a>'; }).join('') +
          '</div>';
        var tb = document.getElementById('sonTemizle');
        if (tb) tb.onclick = function () { localStorage.removeItem('lr_son'); sonKutu.style.display = 'none'; };
      }
    } catch (e) {}
  }
})();
