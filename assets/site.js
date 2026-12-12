(function () {
  // language toggle (default Chinese); remember choice when storage is available
  var body = document.body;
  function setLang(l) {
    body.classList.remove('lang-zh', 'lang-en');
    body.classList.add('lang-' + l);
    document.documentElement.lang = l === 'zh' ? 'zh-Hans' : (l === 'tc' ? 'zh-Hant-HK' : 'en');
    document.querySelectorAll('.lang button').forEach(function (b) {
      b.classList.toggle('on', b.dataset.l === l);
    });
    document.querySelectorAll('[data-ph-zh]').forEach(function (el) {
      el.placeholder = el.getAttribute('data-ph-' + l);
    });
    try { localStorage.setItem('bimlab-lang', l); } catch (e) {}
  }
  var saved = null;
  try { saved = localStorage.getItem('bimlab-lang'); } catch (e) {}
  var q = new URLSearchParams(location.search).get('lang');
  setLang(q || saved || 'zh');
  document.querySelectorAll('.lang button').forEach(function (b) {
    b.addEventListener('click', function () { setLang(b.dataset.l); });
  });

  // mobile menu
  var mb = document.querySelector('.menu-btn'), nav = document.querySelector('nav.main');
  if (mb) mb.addEventListener('click', function () { nav.classList.toggle('open'); });
  if (nav) nav.addEventListener('click', function (e) { if (e.target.tagName === 'A') nav.classList.remove('open'); });

  // autoplay muted clips only while visible
  var clips = document.querySelectorAll('video[data-auto]');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = e.target;
        if (e.isIntersecting) { if (v.preload === 'none') v.preload = 'auto'; var p = v.play(); if (p) p.catch(function () {}); }
        else v.pause();
      });
    }, { threshold: 0.25 });
    clips.forEach(function (v) { io.observe(v); });
  }

  // filter buttons (gallery + publications)
  document.querySelectorAll('.filters').forEach(function (bar) {
    var target = document.querySelector(bar.dataset.target);
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      bar.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); });
      var f = b.dataset.f;
      target.querySelectorAll('[data-dir]').forEach(function (el) {
        el.dataset.hideDir = (f === 'all' || el.dataset.dir === f) ? '' : '1';
        el.style.display = (el.dataset.hideDir || el.dataset.hideQ) ? 'none' : '';
      });
    });
  });
  var s = document.querySelector('input.search');
  if (s) s.addEventListener('input', function () {
    var v = s.value.trim().toLowerCase();
    document.querySelectorAll('.pub').forEach(function (el) {
      el.dataset.hideQ = v && el.textContent.toLowerCase().indexOf(v) < 0 ? '1' : '';
      el.style.display = (el.dataset.hideDir || el.dataset.hideQ) ? 'none' : '';
    });
  });

  // lightbox: every content image except avatars and logos
  var lb = document.createElement('div'); lb.className = 'lb';
  lb.innerHTML = '<img alt=""><p></p>'; document.body.appendChild(lb);
  lb.addEventListener('click', function () { lb.classList.remove('on'); });
  document.addEventListener('click', function (e) {
    var img = e.target.closest('main img, section img');
    if (!img || img.classList.contains('avatar') || img.closest('.logos') || img.closest('.pm')) return;
    e.preventDefault();
    lb.querySelector('img').src = img.currentSrc || img.src;
    var fig = img.closest('figure'), cap = fig && fig.querySelector('figcaption');
    lb.querySelector('p').innerHTML = cap ? cap.innerHTML : (img.alt || '');
    lb.classList.add('on');
  });

  // accordion: expand / collapse all
  var all = document.querySelector('.acc-all');
  if (all) all.addEventListener('click', function () {
    var items = document.querySelectorAll('.acc-item'), open = !Array.prototype.every.call(items, function (d) { return d.open; });
    items.forEach(function (d) { d.open = open; });
    all.querySelectorAll('.zh,.tc,.en').forEach(function (s) {
      s.textContent = open ? ({zh:'全部收起',tc:'全部收起',en:'Collapse all'})[s.className] : ({zh:'全部展开',tc:'全部展開',en:'Expand all'})[s.className];
    });
  });

  // people modal
  var pm = document.getElementById('pm');
  if (pm && window.PEOPLE) {
    var close = function () { pm.classList.remove('on'); };
    pm.addEventListener('click', function (e) { if (e.target === pm || e.target.classList.contains('pm-x')) close(); });
    document.querySelectorAll('[data-pid]').forEach(function (b) {
      b.addEventListener('click', function () {
        var p = window.PEOPLE[b.dataset.pid], en = body.classList.contains('lang-en'), tc = body.classList.contains('lang-tc');
        pm.querySelector('img').src = p.img;
        var zn = tc ? p.zt : p.zh; pm.querySelector('h3').textContent = en ? p.en : (p.zh === p.en ? p.en : zn + '  ' + p.en);
        pm.querySelector('.pm-role').textContent = en ? p.re : (tc ? p.rt : p.rz);
        pm.querySelector('.pm-bio').textContent = (en ? p.be : ((tc ? p.bt : p.bz) || p.be)) || '';
        pm.querySelector('.pm-links').innerHTML = p.links.map(function (l) {
          return '<a href="' + l[1] + '" target="_blank" rel="noopener">' + l[0] + ' ↗</a>';
        }).join('');
        pm.classList.add('on');
      });
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
  }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') lb.classList.remove('on'); });
})();
