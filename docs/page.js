/* Dubai night lights: the page. Data come from data.js, packed from the CSV files by scripts/page_data.py. */
(function () {
  'use strict';
  var D = window.NIGHT, Y = D.years, FIRST = Y[0], LAST = Y[Y.length - 1], NEW_SENSOR = 2014;
  var AR = document.documentElement.lang === 'ar';
  var T = AR ? {
    km2: 'كم²', glow: 'تحت الوهج', times: function (x) { return '\u200E×' + x + '\u200E منذ ' + FIRST; },
    square: 'مربع 1 كم', of: ' من 63',
    old: '<b>أقمار DMSP، من 1992 إلى 2013.</b> خمسة أقمار متعاقبة، لكل منها حساسية مختلفة قليلاً. اقرأ العقود لا السنوات المنفردة.',
    join: '<b>في عام 2014 يتغير جهاز القياس.</b> عام 2013 هو العام الوحيد الذي قيس بالجهازين معاً، وفيه يُظهر الجهاز الجديد أرضاً مضيئة أكثر بنسبة ' + D.join.pct + '%. فمعظم القفزة بين عامي 2013 و2014 سببه الجهاز لا المدينة.',
    'new': '<b>مستشعر VIIRS، منذ 2014.</b> يرى الأضواء الخافتة أفضل من سابقيه، لذلك تبدو الصحراء حول المدينة أكثر سطوعاً مما كانت في السلسلة القديمة.',
    oldName: 'أقمار DMSP', newName: 'VIIRS', join2: 'تغير الجهاز', both: '2013 بالجهاز الجديد',
    parts: ['مناطق مبنية قبل عام 2000', 'مناطق بُنيت بين 2000 و2020', 'ما عدا ذلك: طرق وموانئ ومطارات ومواقع بناء وصحراء'], total: 'المجموع', thousand: ' ألف', play: 'تشغيل', pause: 'إيقاف'
  } : {
    km2: 'km²', glow: 'under the glow', times: function (x) { return '×' + x + ' since ' + FIRST; },
    square: '1 km square', of: ' of 63',
    old: '<b>DMSP satellites, 1992 to 2013.</b> Five of them in turn, each a little different. Read decades here, not single years.',
    join: '<b>In 2014 the instrument changes.</b> 2013 is the one year measured both ways, and the newer sensor shows ' + D.join.pct + '% more land under the glow. Nearly all of the step from 2013 to 2014 is the instrument, not the city.',
    'new': '<b>VIIRS sensor, since 2014.</b> It sees faint light better than the satellites before it, so the desert around the city looks brighter than in the older years.',
    oldName: 'DMSP satellites', newName: 'VIIRS', join2: 'new sensor', both: '2013 by the new sensor',
    parts: ['Built up by 2000', 'Built up 2000 to 2020', 'Everything else: roads, ports, airports, sites, desert'], total: 'Total', thousand: 'K', play: 'Play', pause: 'Pause'
  };
  var $ = function (s) { return document.querySelector(s); };
  var num = function (x) { return Math.round(x).toLocaleString('en-US'); };
  /* Arabic words inside a left-to-right chart keep their own order */
  var own = function (s) { return AR ? '\u2067' + s + '\u2069' : s; };
  var still = window.matchMedia('(prefers-reduced-motion:reduce)').matches;

  /* ---- squares ---- */
  var A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_', code = {}, i;
  for (i = 0; i < 64; i++) code[A[i]] = i;
  var step = 4 + Y.length, n = D.squares.length / step, X = new Uint8Array(n), Z = new Uint8Array(n), V = new Uint8Array(n * Y.length), at = {};
  for (i = 0; i < n; i++) {
    var o = i * step, s = D.squares;
    X[i] = code[s[o]] * 64 + code[s[o + 1]]; Z[i] = code[s[o + 2]] * 64 + code[s[o + 3]];
    for (var k = 0; k < Y.length; k++) V[i * Y.length + k] = code[s[o + 4 + k]];
    at[X[i] + ',' + Z[i]] = i;
  }
  /* night ramp: lightness only goes up with the value */
  var STOPS = [[0, 17, 21, 38], [8, 27, 32, 56], [20, 84, 56, 40], [34, 176, 104, 28], [48, 244, 176, 62], [58, 255, 226, 150], [63, 255, 250, 236]];
  var RAMP = [];
  for (i = 0; i < 64; i++) {
    var b = 1; while (STOPS[b][0] < i) b++;
    var p = STOPS[b - 1], q = STOPS[b], f = (i - p[0]) / (q[0] - p[0]);
    RAMP.push([1, 2, 3].map(function (c) { return Math.round(p[c] + (q[c] - p[c]) * f); }));
  }

  var stage = $('.stage'), cv = $('canvas'), ctx = cv.getContext('2d'), small = document.createElement('canvas');
  small.width = D.columns; small.height = D.rows;
  var sctx = small.getContext('2d'), W = 0, H = 0;
  var now = +$('#year').value, base = FIRST, comparing = false, cut = .5, shown = now, raf = 0;

  function valueAt(i, y) {
    var a = Math.floor(y), t = y - a, r = i * Y.length + (a - FIRST);
    return t ? V[r] * (1 - t) + V[r + 1] * t : V[r];
  }
  function paint(y, x0, x1) {
    var img = sctx.createImageData(D.columns, D.rows), c = W / D.columns, i, v, col;
    for (i = 0; i < n; i++) {
      v = valueAt(i, y); col = RAMP[Math.round(v)];
      var o = (Z[i] * D.columns + X[i]) * 4;
      img.data[o] = col[0]; img.data[o + 1] = col[1]; img.data[o + 2] = col[2];
      img.data[o + 3] = Math.max(0, (v - 6) / 57) * 170;
    }
    sctx.putImageData(img, 0, 0);
    ctx.save(); ctx.beginPath(); ctx.rect(x0, 0, x1 - x0, H); ctx.clip();
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
    ctx.globalAlpha = .55; ctx.drawImage(small, -c * .8, -c * .8, W + c * 1.6, H + c * 1.6);
    ctx.globalAlpha = .5; ctx.drawImage(small, 0, 0, W, H); ctx.globalAlpha = 1;
    for (i = 0; i < n; i++) {
      v = valueAt(i, y); col = RAMP[Math.round(v)];
      var r = c * (.2 + .25 * Math.min(1, v / 50));
      ctx.fillStyle = 'rgb(' + col + ')';
      ctx.beginPath(); ctx.arc((X[i] + .5) * c, (Z[i] + .5) * c, r, 0, 6.2832); ctx.fill();
    }
    ctx.restore();
  }
  function draw() {
    ctx.clearRect(0, 0, W, H);
    if (comparing) { paint(base, 0, W * cut); paint(shown, W * cut, W); } else paint(shown, 0, W);
  }
  function size() {
    var r = Math.min(window.devicePixelRatio || 1, 3); W = Math.round(stage.clientWidth * r); H = Math.round(W * D.rows / D.columns);
    if (cv.width !== W) { cv.width = W; cv.height = H; }
    draw();
  }

  /* ---- year ---- */
  var slider = $('#year'), big = $('.big-year'), note = $('.sensor'), glow = {}, moveCursor = function () { };
  D.glow.forEach(function (g) { glow[g.year] = g.km2; });
  function words() {
    big.textContent = now;
    $('#km2').innerHTML = '<b>' + num(glow[now]) + ' ' + T.km2 + '</b><br>' + T.glow + '<br>' + (now > FIRST ? T.times((glow[now] / glow[FIRST]).toFixed(1)) : '&nbsp;');
    var key = now === 2013 || now === NEW_SENSOR ? 'join' : now < NEW_SENSOR ? 'old' : 'new';
    if (note.dataset.key !== key) { note.dataset.key = key; note.innerHTML = T[key]; }
    note.classList.toggle('new', now >= NEW_SENSOR);
    slider.setAttribute('aria-valuetext', now + ': ' + num(glow[now]) + ' ' + T.km2);
    $('.tag.left').textContent = base; $('.tag.right').textContent = now;
    moveCursor();
  }
  function go(y, glide) {
    now = Math.max(FIRST, Math.min(LAST, y)); slider.value = now; words(); hideTip(stage);
    cancelAnimationFrame(raf);
    /* never blend across the change of sensor: there the picture jumps, as the data do */
    if (!glide || still || Math.abs(shown - now) !== 1 || Math.max(shown, now) === NEW_SENSOR) { shown = now; return draw(); }
    var from = shown, t0 = performance.now();
    (function f(t) { var k = Math.min(1, (t - t0) / 260); shown = k < 1 ? from + (now - from) * Math.max(0, k) : now; draw(); if (k < 1) raf = requestAnimationFrame(f); })(t0);
  }
  slider.min = FIRST; slider.max = LAST;
  slider.addEventListener('input', function () { stop(); go(+slider.value); });
  function place() {                       /* the two tracks share the geometry of the thumb */
    var w = slider.clientWidth, th = 28, x = function (y) { return th / 2 + (w - th) * (y - FIRST) / (LAST - FIRST); };
    var a = $('.seg.old'), b = $('.seg.new'), half = (x(2014) - x(2013)) / 2;
    a.style.left = (x(FIRST) - 6) + 'px'; a.style.width = (x(2013) + half - 3 - x(FIRST) + 6) + 'px';
    b.style.left = (x(NEW_SENSOR) - half + 3) + 'px'; b.style.width = (x(LAST) + 6 - x(NEW_SENSOR) + half - 3) + 'px';
    var e = document.querySelectorAll('.ends span');
    e[0].style.left = (x(FIRST) - 6) + 'px'; e[1].style.left = (x(NEW_SENSOR) - half + 3) + 'px';
  }

  /* ---- play ---- */
  var play = $('.play'), timer = 0;
  function stop() { clearTimeout(timer); timer = 0; play.setAttribute('aria-pressed', 'false'); play.setAttribute('aria-label', T.play); }
  function tick() { if (now >= LAST) return stop(); go(now + 1, true); timer = setTimeout(tick, now === NEW_SENSOR ? 1500 : 420); }
  play.addEventListener('click', function () {
    if (timer) return stop();
    play.setAttribute('aria-pressed', 'true'); play.setAttribute('aria-label', T.pause);
    if (now >= LAST) go(FIRST);
    timer = setTimeout(tick, 350);
  });

  /* ---- two years side by side ---- */
  var cmp = $('#cmp'), knife = $('.cut'), pick = $('#base');
  Y.forEach(function (y) { var e = document.createElement('option'); e.value = e.textContent = y; pick.appendChild(e); });
  function setCut(v) { cut = Math.max(.04, Math.min(.96, v)); knife.style.left = cut * 100 + '%'; knife.setAttribute('aria-valuenow', Math.round(cut * 100)); draw(); }
  cmp.addEventListener('click', function () {
    comparing = !comparing; cmp.setAttribute('aria-pressed', comparing);
    [knife, $('#pick'), $('.tag.left'), $('.tag.right')].forEach(function (e) { e.hidden = !comparing; });
    $('.read').hidden = comparing;
    if (comparing && now === base) go(LAST);
    setCut(.5); hideTip(stage);
  });
  pick.addEventListener('change', function () { base = +pick.value; words(); draw(); });
  knife.addEventListener('pointerdown', function (e) { knife.setPointerCapture(e.pointerId); e.preventDefault(); knife.focus(); });
  knife.addEventListener('pointermove', function (e) { if (knife.hasPointerCapture(e.pointerId)) { var r = stage.getBoundingClientRect(); setCut((e.clientX - r.left) / r.width); } });
  knife.addEventListener('keydown', function (e) { var d = e.key === 'ArrowLeft' ? -.04 : e.key === 'ArrowRight' ? .04 : 0; if (d) { e.preventDefault(); setCut(cut + d); } });

  /* ---- tooltips ---- */
  function tip(host, x, y, html) {
    var t = host.querySelector('.tip'); if (!t) { t = document.createElement('div'); t.className = 'tip'; host.appendChild(t); }
    t.innerHTML = html; t.hidden = false;
    var w = t.offsetWidth / 2 + 4, h = t.offsetHeight + 12;
    t.style.left = Math.max(w, Math.min(host.clientWidth - w, x)) + 'px'; t.style.top = (y - 10 < h - 12 ? y + h + 14 : y - 10) + 'px';
  }
  function hideTip(host) { var t = host.querySelector('.tip'); if (t) t.hidden = true; }
  function overMap(e) {
    var r = cv.getBoundingClientRect(), x = Math.floor((e.clientX - r.left) / r.width * D.columns), y = Math.floor((e.clientY - r.top) / r.height * D.rows), i = at[x + ',' + y];
    if (i === undefined) return hideTip(stage);
    var a = comparing ? base : FIRST, val = function (y) { return y + ': <b>' + V[i * Y.length + y - FIRST] + '</b>' + T.of; };
    tip(stage, (x + .5) / D.columns * r.width, y / D.rows * r.height, T.square + '<br>' + (now === a ? '' : val(a) + '<br>') + val(now));
  }
  cv.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') overMap(e); });
  cv.addEventListener('click', overMap);
  cv.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') hideTip(stage); });

  /* ---- charts ---- */
  var NS = 'http://www.w3.org/2000/svg';
  function el(p, name, a, text) { var e = document.createElementNS(NS, name); for (var k in a) e.setAttribute(k, a[k]); if (text !== undefined) e.textContent = text; p.appendChild(e); return e; }
  function board(host, h, label) {
    var old = host.querySelector('svg'); if (old) old.remove(); hideTip(host);
    var w = host.clientWidth, v = el(host, 'svg', { viewBox: '0 0 ' + w + ' ' + h, height: h, role: 'img', 'aria-label': label }); return [v, w];
  }
  function round(x, y, w, h, r) { return 'M' + x + ' ' + (y + h) + 'V' + (y + r) + 'q0 ' + -r + ' ' + r + ' ' + -r + 'h' + (w - 2 * r) + 'q' + r + ' 0 ' + r + ' ' + r + 'V' + (y + h) + 'z'; }

  function chartGlow() {
    var host = $('#c-glow'), wide = host.clientWidth > 640, h = wide ? 380 : 300, B = board(host, h, host.dataset.label), v = B[0], w = B[1];
    var L = 44, R = 14, top = 46, bot = h - 30, max = 3000;
    var x = function (y) { return L + 8 + (w - L - R - 16) * (y - FIRST) / (LAST - FIRST); }, y = function (k) { return bot - (bot - top) * k / max; };
    [0, 1000, 2000, 3000].forEach(function (k) {
      el(v, 'line', { x1: L, x2: w - R, y1: y(k), y2: y(k), stroke: k ? 'var(--line)' : 'var(--axis)' });
      el(v, 'text', { x: L - 8, y: y(k) + 4, 'text-anchor': 'end' }, num(k));
    });
    (wide ? [1992, 1996, 2000, 2004, 2008, 2012, 2016, 2020, 2024] : [1992, 2000, 2008, 2016, 2024]).forEach(function (t) { el(v, 'text', { x: x(t), y: h - 8, 'text-anchor': 'middle' }, t); });
    /* the break: a gap in the line and a rule with its name */
    var g = (x(2013) + x(2014)) / 2;
    el(v, 'line', { x1: g, x2: g, y1: top - 14, y2: bot, stroke: 'var(--text2)', 'stroke-width': 1.5, 'stroke-dasharray': '6 4' });
    el(v, 'text', { x: g - 9, y: top - 20, 'text-anchor': 'end' }, own(T.oldName));
    el(v, 'text', { x: g + 9, y: top - 20 }, own(T.newName));
    var cur = el(v, 'line', { y1: top, y2: bot, stroke: 'var(--axis)', 'stroke-width': 1 });
    [D.glow.filter(function (d) { return d.year < NEW_SENSOR; }), D.glow.filter(function (d) { return d.year >= NEW_SENSOR; })].forEach(function (part, j) {
      el(v, 'polyline', { points: part.map(function (d) { return x(d.year) + ',' + y(d.km2); }).join(' '), fill: 'none', stroke: j ? 'var(--s1)' : 'var(--s2)', 'stroke-width': 2.5, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' });
    });
    el(v, 'circle', { cx: x(2013), cy: y(D.join['new']), r: 5, fill: 'var(--bg)', stroke: 'var(--s1)', 'stroke-width': 2 });
    if (wide) el(v, 'text', { x: x(2013) - 12, y: y(D.join['new']) - 6, 'text-anchor': 'end' }, own(T.both + ': ' + num(D.join['new'])));
    el(v, 'text', { x: x(FIRST) - 2, y: y(glow[FIRST]) + 24, 'class': 'v' }, own(num(glow[FIRST]) + ' ' + T.km2));
    el(v, 'text', { x: x(LAST) + 6, y: y(glow[LAST]) - 14, 'text-anchor': 'end', 'class': 'v' }, own(num(glow[LAST]) + ' ' + T.km2));
    var dot = el(v, 'circle', { r: 6, stroke: 'var(--bg)', 'stroke-width': 2 });
    moveCursor = function () { cur.setAttribute('x1', x(now)); cur.setAttribute('x2', x(now)); dot.setAttribute('cx', x(now)); dot.setAttribute('cy', y(glow[now])); dot.setAttribute('fill', now < NEW_SENSOR ? 'var(--s2)' : 'var(--s1)'); };
    moveCursor();
    v.style.touchAction = 'pan-y'; v.style.cursor = 'pointer';
    var hit = function (e) {
      var r = v.getBoundingClientRect(), t = Math.max(FIRST, Math.min(LAST, Math.round(FIRST + (e.clientX - r.left - x(FIRST)) / (x(LAST) - x(FIRST)) * (LAST - FIRST))));
      stop(); go(t); tip(host, x(t), y(glow[t]), '<b>' + t + '</b>: ' + num(glow[t]) + ' ' + T.km2 + '<br>' + (t < NEW_SENSOR ? T.oldName : T.newName) + (t === 2013 ? '<br>' + T.both + ': ' + num(D.join['new']) : ''));
    };
    v.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse' || e.buttons) hit(e); });
    v.addEventListener('pointerdown', hit); v.addEventListener('pointerleave', function () { hideTip(host); });
  }

  function chartLight() {
    var host = $('#c-light'), rows = D.light.filter(function (d) { return d.year >= 2013; }), wide = host.clientWidth > 640, h = wide ? 360 : 300, B = board(host, h, host.dataset.label), v = B[0], w = B[1];
    var L = 44, top = 30, bot = h - 30, max = 100000, band = (w - L) / rows.length, bw = Math.min(wide ? 44 : 24, band * .74), y = function (k) { return bot - (bot - top) * k / max; };
    [0, 50000, 100000].forEach(function (k) { el(v, 'line', { x1: L, x2: w, y1: y(k), y2: y(k), stroke: k ? 'var(--line)' : 'var(--axis)' }); el(v, 'text', { x: L - 8, y: y(k) + 4, 'text-anchor': 'end' }, k ? k / 1000 + 'K' : 0); });
    rows.forEach(function (d, j) {
      var x = L + band * (j + .5) - bw / 2, low = 0;
      [['old', 1], ['mid', 2], ['rest', 3]].forEach(function (p, q) {
        var a = y(low + d[p[0]]), b = y(low) - (q ? 2 : 0); low += d[p[0]];
        el(v, 'path', { d: q === 2 ? round(x, a, bw, b - a, 4) : 'M' + x + ' ' + a + 'h' + bw + 'V' + b + 'h' + -bw + 'z', fill: 'var(--s' + p[1] + ')' });
      });
      if (!j || j === rows.length - 1) el(v, 'text', { x: x + bw / 2, y: y(d.total) - 9, 'text-anchor': 'middle', 'class': 'v' }, (d.total / 1000).toFixed(1) + 'K');
      if (wide || j % 3 === 0 || j === rows.length - 1) if (wide || rows.length - 1 - j !== 1 && rows.length - 1 - j !== 2) el(v, 'text', { x: x + bw / 2, y: h - 8, 'text-anchor': 'middle' }, d.year);
      var zone = el(v, 'rect', { x: L + band * j, y: top, width: band, height: bot - top, fill: 'transparent' });
      var say = function () { tip(host, x + bw / 2, y(d.total) - 14, '<b>' + d.year + '</b><br>' + T.parts.map(function (t, q) { return t.split(':')[0] + ': ' + num([d.old, d.mid, d.rest][q]); }).join('<br>') + '<br>' + T.total + ': <b>' + num(d.total) + '</b>'); };
      zone.addEventListener('pointerenter', say); zone.addEventListener('click', say); zone.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') hideTip(host); });
    });
  }
  $('#legend').innerHTML = T.parts.map(function (t, j) { return '<li><i style="background:var(--s' + (j + 1) + ')"></i>' + t + '</li>'; }).join('');
  var lights = {}; D.light.forEach(function (d) { lights[d.year] = d.total; });
  $('#table tbody').innerHTML = D.glow.map(function (g) { return '<tr><th scope="row">' + g.year + '</th><td>' + (g.year < NEW_SENSOR ? 'DMSP ' + g.satellite : 'VIIRS') + '</td><td>' + num(g.km2) + '</td><td>' + (lights[g.year] ? num(lights[g.year]) : '') + '</td></tr>'; }).join('');

  $('#theme').addEventListener('click', function () {
    var t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'; document.documentElement.dataset.theme = t;
    try { localStorage.setItem('theme', t); } catch (e) { }
  });
  function all() { size(); place(); chartGlow(); chartLight(); words(); }
  var wait = 0, lastW = innerWidth;
  window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(wait); wait = setTimeout(all, 120); });
  all(); if (document.fonts) document.fonts.ready.then(all);
})();
