/* Page motion and navigation aids */
(function () {
  var body = document.body;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var motion = !reduce && 'IntersectionObserver' in window;
  if (motion) document.documentElement.classList.add('motion');
  function L(zh, tc, en) {
    return '<span class="zh">' + zh + '</span><span class="tc">' + tc + '</span><span class="en">' + en + '</span>';
  }

  /* ---------- show-more for long grids (index page) ---------- */
  [['.projects', 3, ['查看全部 {n} 个项目', '查看全部 {n} 個項目', 'Show all {n} projects']],
   ['.awards', 3, ['查看全部 {n} 项荣誉', '查看全部 {n} 項榮譽', 'Show all {n} awards']],
   ['.vgrid', 4, ['查看全部 {n} 段视频', '查看全部 {n} 段視頻', 'Show all {n} videos']]].forEach(function (cfg) {
    var g = document.querySelector(cfg[0]); if (!g) return;
    var kids = Array.prototype.slice.call(g.children); if (kids.length <= cfg[1]) return;
    var extra = kids.slice(cfg[1]);
    extra.forEach(function (k) { k.classList.add('more-hidden'); });
    var t = cfg[2].map(function (s) { return s.replace('{n}', kids.length); });
    var w = document.createElement('div'); w.className = 'more-wrap';
    var b = document.createElement('button'); b.type = 'button'; b.className = 'more-btn';
    b.innerHTML = L(t[0], t[1], t[2]);
    b.addEventListener('click', function () {
      var open = !b.classList.contains('open');
      b.classList.toggle('open', open);
      extra.forEach(function (k) { k.classList.toggle('more-hidden', !open); if (open) { k.classList.remove('rv'); } });
      b.innerHTML = open ? L('收起', '收起', 'Show less') : L(t[0], t[1], t[2]);
      if (!open) g.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    w.appendChild(b); g.parentNode.insertBefore(w, g.nextSibling);
  });

  /* ---------- section rail, active nav, progress, back-to-top ---------- */
  var header = document.querySelector('header.site');
  var prog = document.createElement('div'); prog.className = 'hdr-progress';
  if (header) header.appendChild(prog);
  var secs = [['news', '最新亮点', '最新亮點', 'Highlights'], ['flagship', '旗舰成果', '旗艦成果', 'Flagship'],
    ['research', '研究方向', '研究方向', 'Research'], ['videos', '演示视频', '演示視頻', 'Demos'],
    ['projects', '项目', '項目', 'Projects'], ['awards', '荣誉与媒体', '榮譽與媒體', 'Awards & Media'],
    ['publications', '论文与专利', '論文與專利', 'Publications'], ['team', '团队', '團隊', 'Team']]
    .filter(function (s) { return document.getElementById(s[0]); });
  var rail = null, railLinks = [], countEl = null;
  if (secs.length) {
    rail = document.createElement('nav'); rail.className = 'rail'; rail.setAttribute('aria-label', 'Sections');
    secs.forEach(function (s, i) {
      var a = document.createElement('a'); a.href = '#' + s[0];
      a.innerHTML = '<span class="lbl">' + L(s[1], s[2], s[3]) + '</span><span class="n">' + String(i + 1).padStart(2, '0') + '</span><span class="dot"></span>';
      rail.appendChild(a); railLinks.push(a);
    });
    countEl = document.createElement('div'); countEl.className = 'count'; rail.appendChild(countEl);
    body.appendChild(rail);
  }
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('header.site nav.main a'));
  var toTop = document.createElement('button'); toTop.type = 'button'; toTop.className = 'to-top'; toTop.setAttribute('aria-label', 'Back to top');
  toTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); });
  body.appendChild(toTop);

  var ticking = false;
  function onScroll() {
    ticking = false;
    var y = window.scrollY, h = document.documentElement.scrollHeight - window.innerHeight;
    prog.style.transform = 'scaleX(' + (h > 0 ? Math.min(y / h, 1) : 0) + ')';
    if (header) header.classList.toggle('scrolled', y > 10);
    toTop.classList.toggle('show', y > window.innerHeight);
    if (!secs.length) return;
    var line = y + window.innerHeight * 0.45, cur = -1;
    if (!tops) tops = secs.map(function (s) { return document.getElementById(s[0]).getBoundingClientRect().top + window.scrollY; });
    tops.forEach(function (t, i) { if (t <= line) cur = i; });
    if (y + window.innerHeight >= document.documentElement.scrollHeight - 4) cur = secs.length - 1;
    rail.classList.toggle('show', cur >= 0);
    railLinks.forEach(function (a, i) { a.classList.toggle('active', i === cur); });
    if (cur >= 0) countEl.textContent = String(cur + 1).padStart(2, '0') + ' / ' + String(secs.length).padStart(2, '0');
    var id = cur >= 0 ? secs[cur][0] : '';
    navLinks.forEach(function (a) { a.classList.toggle('active', !!id && a.getAttribute('href').split('#')[1] === id); });
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  var tops = null;
  function reset() { tops = null; onScroll(); }
  window.addEventListener('resize', reset); window.addEventListener('load', reset);
  document.addEventListener('click', function (e) { if (e.target.closest('.more-btn, .acc-chip')) setTimeout(reset, 50); });
  onScroll();

  if (!motion) return;

  /* ---------- hero: panel unfolds from the left ---------- */
  var hero = document.querySelector('.hero');
  if (hero) {
    var eb = hero.querySelector('.eyebrow');
    if (eb) eb.innerHTML = '<span>' + eb.innerHTML + '</span>';
    var h1 = hero.querySelector('h1'), maxN = 0;
    if (h1) {
      Array.prototype.forEach.call(h1.children, function (span) {
        var n = 0, isZh = !span.classList.contains('en');
        span.innerHTML = span.innerHTML.split(/<br\s*\/?>/i).map(function (line) {
          var tmp = document.createElement('div'); tmp.innerHTML = line;
          var text = tmp.textContent;
          var parts = isZh ? Array.from(text) : text.split(/(\s+)/).filter(Boolean);
          return parts.map(function (p) {
            if (/^\s+$/.test(p)) return p;
            return '<span class="ch" style="--c:' + (n++) + '">' + p.replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</span>';
          }).join('');
        }).join('<br>');
        if (span.offsetParent !== null || getComputedStyle(span).display !== 'none') maxN = Math.max(maxN, n);
      });
      h1.classList.add('split');
    }
    var t1 = 0.75 + maxN * 0.055 + 0.45;
    hero.style.setProperty('--t1', t1.toFixed(2) + 's');
    var started = false;
    function start() {
      if (started) return; started = true;
      requestAnimationFrame(function () { requestAnimationFrame(function () { hero.classList.add('play'); }); });
      setTimeout(function () { hero.classList.add('done'); }, (t1 + 1.4) * 1000);
    }
    // wait for web fonts so the text does not reflow mid-animation (max 700 ms)
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(start);
    setTimeout(start, 700);
  }

  /* ---------- scroll reveal with sibling stagger ---------- */
  var sel = ['.sec-head', '.flag-intro > *', '.modules > *', '.kpis > *', '.pilot', '.robot-strip', '.dirs > *', '.acc-item',
    '.vfeature', '.vgrid > *', '.projects > *', '.lifting', '.awards > *', '.award-text', '.media-list > a', '.pubs > *',
    '.patents > *', '.ext', '.pi', '.people > *', '.alumni > *', '.news > *', '.stat'].join(',');
  var els = Array.prototype.slice.call(document.querySelectorAll(sel)).filter(function (e) { return !e.closest('.hero') && !e.classList.contains('more-hidden'); });
  els.forEach(function (e) {
    var sibs = Array.prototype.filter.call(e.parentNode.children, function (c) { return els.indexOf(c) >= 0; });
    e.classList.add('rv');
    if (e.matches('.dirs > *, .vgrid > *, .people > *, .alumni > *')) e.classList.add('rv-zoom');
    if (e.matches('.media-list > a, .acc-item')) e.classList.add('rv-left');
    e.style.transitionDelay = Math.min(sibs.indexOf(e), 7) * 80 + 'ms';
  });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var e = en.target; io.unobserve(e);
      e.classList.add('in');
      if (e.matches('.stat, .kpi')) count(e.querySelector('b'));
      setTimeout(function () { e.classList.remove('rv', 'rv-zoom', 'rv-left', 'in'); e.style.transitionDelay = ''; }, 1400);
    });
  }, { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });
  els.forEach(function (e) { io.observe(e); });

  function count(b) {
    if (!b || b.children.length) return;
    var m = b.textContent.trim().match(/^(\d+(?:\.\d+)?)(\D*)$/);
    if (!m) return;
    var end = parseFloat(m[1]), dec = (m[1].split('.')[1] || '').length, suf = m[2], t0 = null, dur = 1300;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min((t - t0) / dur, 1);
      b.textContent = (end * (1 - Math.pow(1 - p, 3))).toFixed(dec) + suf;
      if (p < 1) requestAnimationFrame(step);
    }
    b.textContent = (0).toFixed(dec) + suf;
    requestAnimationFrame(step);
  }
})();
