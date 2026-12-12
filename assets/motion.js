/* Page motion: hero intro, scroll reveals, counters, progress bar, parallax */
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var root = document.documentElement;
  if (reduce || !('IntersectionObserver' in window)) return;
  root.classList.add('motion');

  // scroll progress bar + header shadow
  var bar = document.createElement('div'); bar.className = 'scroll-bar'; document.body.appendChild(bar);
  var header = document.querySelector('header.site');
  var hero = document.querySelector('.hero'), heroWrap = hero && hero.querySelector('.wrap'), heroVid = hero && hero.querySelector('video');
  var ticking = false;
  function onScroll() {
    var y = window.scrollY, h = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.transform = 'scaleX(' + (h > 0 ? y / h : 0) + ')';
    if (header) header.classList.toggle('scrolled', y > 10);
    if (hero && y < hero.offsetHeight) {
      var k = y / hero.offsetHeight;
      heroWrap.style.transform = 'translateY(' + (y * 0.28) + 'px)';
      heroWrap.style.opacity = String(1 - k * 1.1);
      if (heroVid) heroVid.style.transform = 'scale(' + (1 + k * 0.08) + ')';
    }
    ticking = false;
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  // hero: split headline into lines, then play the intro
  if (hero) {
    hero.querySelectorAll('h1 > span').forEach(function (s) {
      s.innerHTML = s.innerHTML.split(/<br\s*\/?>/i).map(function (l, i) {
        return '<span class="ln"><span style="--i:' + i + '">' + l + '</span></span>';
      }).join('');
    });
    var cue = document.createElement('a'); cue.className = 'scroll-cue'; cue.href = '#news'; cue.setAttribute('aria-label', 'Scroll down');
    hero.appendChild(cue);
    requestAnimationFrame(function () { requestAnimationFrame(function () { hero.classList.add('play'); }); });
  }

  // scroll reveal with sibling stagger
  var sel = ['.sec-head', '.flag-intro > *', '.modules > *', '.kpis > *', '.pilot', '.robot-strip', '.dirs > *', '.acc-item',
    '.vfeature', '.vgrid > *', '.projects > *', '.lifting', '.awards > *', '.award-text', '.media-list > a', '.pubs > *',
    '.patents > *', '.ext', '.pi', '.people > *', '.alumni > *', '.news > *', '.stat'].join(',');
  var els = Array.prototype.slice.call(document.querySelectorAll(sel)).filter(function (e) { return !e.closest('.hero'); });
  els.forEach(function (e) {
    var sibs = Array.prototype.filter.call(e.parentNode.children, function (c) { return els.indexOf(c) >= 0; });
    var i = sibs.indexOf(e);
    e.classList.add('rv');
    if (e.matches('.dirs > *, .vgrid > *, .people > *, .alumni > *')) e.classList.add('rv-zoom');
    if (e.matches('.media-list > a, .acc-item')) e.classList.add('rv-left');
    e.style.transitionDelay = Math.min(i, 7) * 80 + 'ms';
  });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var e = en.target; io.unobserve(e);
      e.classList.add('in');
      if (e.querySelector && e.matches('.stat, .kpi')) count(e.querySelector('b'));
      // release the reveal transition so hover effects stay snappy
      setTimeout(function () { e.classList.remove('rv', 'rv-zoom', 'rv-left', 'in'); e.style.transitionDelay = ''; }, 1400);
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  els.forEach(function (e) { io.observe(e); });

  // count-up numbers (only plain numbers like 65, 6+, 89.4%)
  function count(b) {
    if (!b || b.children.length) return;
    var m = b.textContent.trim().match(/^(\d+(?:\.\d+)?)(\D*)$/);
    if (!m) return;
    var end = parseFloat(m[1]), dec = (m[1].split('.')[1] || '').length, suf = m[2], t0 = null, dur = 1300;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min((t - t0) / dur, 1), v = end * (1 - Math.pow(1 - p, 3));
      b.textContent = v.toFixed(dec) + suf;
      if (p < 1) requestAnimationFrame(step);
    }
    b.textContent = (0).toFixed(dec) + suf;
    requestAnimationFrame(step);
  }
  // kpis are observed through their own reveal
})();
