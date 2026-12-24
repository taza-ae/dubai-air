/* Dubai air: the page. Data come from data.js, packed from the CSV files by scripts/page_data.py. */
(function () {
  'use strict';
  var D = window.AIR, HAZY = 50, AR = document.documentElement.lang === 'ar';
  var MONTHS = AR ? ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
    : ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var SHORT = AR ? MONTHS : MONTHS.map(function (m) { return m.slice(0, 3); });
  /* Arabic counts days four ways: one, two, 3 to 10, 11 and more */
  var arDays = function (n) { n = n > 100 ? n % 100 : n; return n === 1 ? 'يوم' : n === 2 ? 'يومان' : n >= 3 && n <= 10 ? 'أيام' : 'يوماً'; };
  var T = AR ? {
    under: function (n, all) { return (n > 2 && n < 11 ? 'أيام مغبرة' : n > 10 ? 'يوماً مغبراً' : n === 2 ? 'يومان مغبران' : n === 1 ? 'يوم مغبر' : 'أيام مغبرة') + '<br>من ' + all; },
    average: function (a, b) { return 'متوسط ' + (b - a + 1) + ' عاماً'; }, year: function (y, n) { return 'عام ' + y + '، الأيام المغبرة: ' + n; },
    kind: ['موسم صافٍ', 'غبار متقطع', 'موسم الغبار', 'ذروة موسم الغبار'],
    pickMonth: function (m, n) { return m + '، ' + n + ' ' + arDays(n) + ' مغبرة'; },
    hazy: 'مغبر', very: 'شديد الغبار', depth: 'مؤشر الغبار', days: function (n) { return n + ' ' + arDays(n); }, ofHaze: 'أيام مغبرة', change: 'قمر جديد',
    gap: ['تقارير', 'ناقصة'], air: ['غبار مع رؤية لا تتجاوز 5 كم', 'غبار مع رؤية أبعد من 5 كم'], total: 'المجموع', play: 'تشغيل السنوات', pause: 'إيقاف',
    note: function (y) { return 'منذ أبريل 2022 تأتي البيانات من قمر صناعي آخر. لا تقارن عام ' + y + ' بالأعوام السابقة لعام 2022.'; }
  } : {
    under: function (n, all) { return (n === 1 ? 'hazy day' : 'hazy days') + '<br>out of ' + all; },
    average: function (a, b) { return a + ' to ' + b; }, year: function (y, n) { return y + ': ' + n + ' hazy days'; },
    kind: ['clear season', 'haze comes and goes', 'dust season', 'peak of the dust season'],
    pickMonth: function (m, n) { return m + ', ' + n + ' hazy days'; },
    hazy: 'hazy', very: 'very hazy', depth: 'Optical depth', days: function (n) { return n + (n === 1 ? ' day' : ' days'); }, ofHaze: 'hazy', change: 'new satellite',
    gap: ['reports', 'missing'], air: ['Dust with visibility of 5 km or less', 'Dust, visibility above 5 km'], total: 'Total', play: 'Play the years', pause: 'Pause',
    note: function (y) { return 'Since April 2022 the data come from another satellite. Do not compare ' + y + ' with the years before 2022.'; }
  };
  var $ = function (s) { return document.querySelector(s); };
  var root = document.documentElement, still = window.matchMedia('(prefers-reduced-motion:reduce)').matches;
  var own = function (s) { return AR ? '\u2067' + s + '\u2069' : s; };   /* Arabic words inside a left-to-right chart keep their order */

  /* ---- days ---- */
  var A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_', code = {}, i;
  for (i = 0; i < 64; i++) code[A[i]] = i;
  var day0 = Date.parse(D.first + 'T00:00:00Z'), N = D.days.length / 2, V = [], C = {}, H = {}, Y0 = +D.first.slice(0, 4);
  for (i = 0; i < N; i++) {
    var v = code[D.days[2 * i]] * 64 + code[D.days[2 * i + 1]], d = new Date(day0 + i * 864e5), y = d.getUTCFullYear(), m = d.getUTCMonth();
    V.push(v); C[y] = C[y] || MONTHS.map(function () { return []; });
    if (v < 4095) C[y][m][d.getUTCDate() - 1] = v;
  }
  function length(y, m) { return new Date(Date.UTC(y, m + 1, 0)).getUTCDate(); }
  function filled(y, m) { return C[y][m].filter(function () { return true; }).length; }
  var ALL = Object.keys(C).map(Number), FULL = [];
  ALL.forEach(function (y) {
    H[y] = C[y].map(function (days, m) { return filled(y, m) === length(y, m) ? days.filter(function (v) { return v >= HAZY; }).length : null; });
    if (H[y].every(function (n) { return n !== null; })) FULL.push(y);
  });
  var LAST = FULL[FULL.length - 1], NEW = D.change[0], sum = function (a) { return a.reduce(function (p, q) { return p + q; }, 0); };
  /* the average year: the mean of each date, and how often that date was hazy */
  var MEAN = MONTHS.map(function (_, m) {
    var out = [];
    for (var k = 0; k < length(2001, m); k++) {
      var a = FULL.filter(function (y) { return y >= D.normal[0] && y <= D.normal[1]; }).map(function (y) { return C[y][m][k]; });
      out.push([sum(a) / a.length, a.filter(function (v) { return v >= HAZY; }).length / a.length]);
    }
    return out;
  });
  function series(y) { return y ? C[y].map(function (days) { return days.map(function (v) { return [v, v >= HAZY ? 1 : 0]; }); }) : MEAN; }
  function hazyIn(y, m) { return y ? H[y][m] : Math.round(D.months[m].hazy); }
  function kind(n) { return n >= 20 ? 3 : n >= 11.5 ? 2 : n >= 3 ? 1 : 0; }

  /* ---- colours ---- */
  function hex(c) { return [1, 3, 5].map(function (k) { return parseInt(c.substr(k, 2), 16); }); }
  function mix(a, b, t) { a = hex(a); b = hex(b); return 'rgb(' + a.map(function (x, k) { return Math.round(x + (b[k] - x) * t); }) + ')'; }
  var RAMP = { light: ['#f6efe2', '#ecd3a0', '#dca557', '#b86f25', '#7a3d12', '#3f1c08'], dark: ['#2a2622', '#5a4326', '#94652a', '#c98d3c', '#ecc27a', '#fff0cf'] };
  /* clear, in between, dusty: the middle stop keeps blue and sand from mixing into green */
  var SKY = { light: [['#9ed6f5', '#ecdcbc', '#e2a95a'], ['#e6f5fc', '#f8f2e4', '#f7e4c4']], dark: [['#0c2a40', '#33302e', '#4c2e10'], ['#143f5c', '#4d4338', '#6d4719']] };
  var BAR = { light: ['#2c5a78', '#97400c'], dark: ['#7fa8c0', '#ffb454'] };
  function mode() { return root.dataset.theme === 'dark' ? 'dark' : 'light'; }
  function ramp(t) { var r = RAMP[mode()], k = Math.min(.9999, Math.max(0, t)) * 5, j = Math.floor(k); return mix(r[j], r[j + 1], k - j); }

  /* ---- the ring ---- */
  var stage = $('.stage'), cv = $('canvas'), ctx = cv.getContext('2d'), W = 0, year = 0, month = 6, cur = null, sky = null, raf = 0;
  var labels = MONTHS.map(function (name, m) {
    var b = document.createElement('button'), an = (m + .5) * Math.PI / 6;
    b.type = 'button'; b.className = 'month'; b.innerHTML = '<span></span><b></b>'; b.firstChild.textContent = SHORT[m];
    b.style.left = 50 + 43 * Math.sin(an) + '%'; b.style.top = 50 - 43 * Math.cos(an) + '%';
    b.addEventListener('click', function () { choose(m); });
    b.addEventListener('keydown', function (e) {
      var s = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
      if (s) { e.preventDefault(); choose((month + s + 12) % 12); labels[month].focus(); }
    });
    stage.appendChild(b); return b;
  });
  function draw() {
    var c = W / 2, r0 = W * .2, span = W * .146, bar = BAR[mode()], strong = root.dataset.theme === 'dark' ? 'rgba(255,255,255,' : 'rgba(13,36,54,';
    ctx.clearRect(0, 0, W, W);
    ctx.lineWidth = Math.max(1, W / 700); ctx.strokeStyle = strong + '.22)';
    ctx.beginPath(); ctx.arc(c, c, r0 + span * HAZY / 100, 0, 6.2832); ctx.stroke();
    cur.forEach(function (days, m) {
      ctx.globalAlpha = m === month ? 1 : .72;
      var step = Math.PI / 6 * .94 / days.length, a = (m + .03) * Math.PI / 6 - Math.PI / 2;
      days.forEach(function (d) {
        var r1 = r0 + Math.max(W * .006, span * Math.min(d[0], 100 + Math.max(0, d[0] - 100) * .1) / 100);
        ctx.fillStyle = mix(bar[0], bar[1], d[1]);
        ctx.beginPath(); ctx.arc(c, c, r1, a + step * .1, a + step * .9); ctx.arc(c, c, r0, a + step * .9, a + step * .1, true); ctx.fill();
        a += step;
      });
    });
    ctx.globalAlpha = 1;
    /* a thick arc under the chosen month */
    ctx.strokeStyle = strong + '.9)'; ctx.lineWidth = W * .009; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(c, c, r0 - W * .016, (month + .08) * Math.PI / 6 - Math.PI / 2, (month + .92) * Math.PI / 6 - Math.PI / 2); ctx.stroke();
  }
  function paintSky(t) { var s = SKY[mode()], st = $('.sky').style; sky = t; ['--top', '--low'].forEach(function (n, j) { st.setProperty(n, t < .5 ? mix(s[j][0], s[j][1], t * 2) : mix(s[j][1], s[j][2], t * 2 - 1)); }); }
  function show(glide) {
    var to = series(year), t1 = Math.min(1, hazyIn(year, month) / 27), from = cur, s0 = sky;
    cancelAnimationFrame(raf);
    words();
    if (!glide || still || !from) { cur = to; paintSky(t1); return draw(); }
    var t0 = performance.now();
    (function f(t) {
      var k = Math.max(0, Math.min(1, (t - t0) / 320)); k = k * (2 - k);
      cur = k < 1 ? to.map(function (days, m) { return days.map(function (d, j) { var a = from[m][j] || d; return [a[0] + (d[0] - a[0]) * k, a[1] + (d[1] - a[1]) * k]; }); }) : to;
      paintSky(s0 + (t1 - s0) * k); draw(); if (k < 1) raf = requestAnimationFrame(f);
    })(t0);
  }
  var slider = $('#year'), note = $('.note');
  function words() {
    var n = hazyIn(year, month), all = length(year || 2001, month), avg = D.months[month];
    $('.now span').textContent = MONTHS[month]; $('.now b').textContent = n; $('.now p').innerHTML = T.under(n, all);
    labels.forEach(function (b, m) {
      var k = hazyIn(year, m); b.lastChild.textContent = k; b.setAttribute('aria-pressed', m === month); b.setAttribute('aria-label', T.pickMonth(MONTHS[m], k)); b.tabIndex = m === month ? 0 : -1;
    });
    $('#which').textContent = year ? T.year(year, sum(H[year])) : T.average(D.normal[0], D.normal[1]);
    $('#avg').setAttribute('aria-pressed', !year); root.classList.toggle('one-year', !!year);
    slider.setAttribute('aria-valuetext', $('#which').textContent);
    note.textContent = year >= NEW ? T.note(year) : ''; note.hidden = year < NEW;
    $('#m-name').textContent = MONTHS[month]; $('#m-kind').textContent = T.kind[kind(avg.hazy)];
    $('#s-dust').textContent = avg.dust; $('#s-low').textContent = avg.low; $('#s-pm').textContent = avg.pm25;
    document.querySelectorAll('[data-days]').forEach(function (e) { e.textContent = AR ? arDays(+e.previousElementSibling.textContent) : +e.previousElementSibling.textContent === 1 ? 'day' : 'days'; });
  }
  function choose(m) { month = m; show(true); }
  cv.addEventListener('click', function (e) {
    var r = cv.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
    if (Math.sqrt(x * x + y * y) < r.width * .19) return;
    choose(Math.floor(((Math.atan2(x, -y) + 6.2832) % 6.2832) / (Math.PI / 6)) % 12);
  });

  /* ---- years ---- */
  slider.min = FULL[0]; slider.max = LAST; slider.value = LAST;
  function setYear(y, glide) { year = y; if (y) { slider.value = y; if (pick.value !== String(y)) { pick.value = y; chartDays(); } } show(glide); }
  slider.addEventListener('input', function () { stop(); setYear(+slider.value, true); });
  $('#avg').addEventListener('click', function () { stop(); setYear(year ? 0 : +slider.value, true); });
  function place() {
    var w = slider.clientWidth, th = 28, x = function (y) { return th / 2 + (w - th) * (y - FULL[0]) / (LAST - FULL[0]); }, half = (x(1) - x(0)) / 2, a = $('.seg.old').style, b = $('.seg.new').style, e = document.querySelectorAll('.ends span');
    a.left = x(FULL[0]) - 6 + 'px'; a.width = x(NEW) - half - 3 - x(FULL[0]) + 6 + 'px'; b.left = x(NEW) - half + 3 + 'px'; b.width = x(LAST) + 6 - x(NEW) + half - 3 + 'px';
    e[0].style.left = x(FULL[0]) - 6 + 'px'; e[1].style.right = w - x(LAST) - 6 + 'px';
  }
  var play = $('.play'), timer = 0;
  function stop() { clearTimeout(timer); timer = 0; play.setAttribute('aria-pressed', 'false'); play.setAttribute('aria-label', T.play); }
  function tick() { if (year >= LAST) return stop(); setYear(year + 1, true); timer = setTimeout(tick, year === NEW ? 1900 : 750); }
  play.addEventListener('click', function () {
    if (timer) return stop();
    play.setAttribute('aria-pressed', 'true'); play.setAttribute('aria-label', T.pause);
    if (!year || year >= LAST) setYear(FULL[0], true);
    timer = setTimeout(tick, 750);
  });

  /* ---- tooltips and svg ---- */
  function tip(host, x, y, html) {
    var t = host.querySelector('.tip'); if (!t) { t = document.createElement('div'); t.className = 'tip'; host.appendChild(t); }
    t.innerHTML = html; t.hidden = false;
    var w = t.offsetWidth / 2 + 2, h = t.offsetHeight + 10;
    t.style.left = Math.max(w, Math.min(host.clientWidth - w, x)) + 'px'; t.style.top = (y < h ? y + h + 24 : y - 8) + 'px';
  }
  function hideTip(host) { var t = host.querySelector('.tip'); if (t) t.hidden = true; }
  var NS = 'http://www.w3.org/2000/svg';
  function el(p, name, a, text) { var e = document.createElementNS(NS, name); for (var k in a) e.setAttribute(k, a[k]); if (text !== undefined) e.textContent = text; p.appendChild(e); return e; }
  function board(host, h) {
    var old = host.querySelector('svg'); if (old) old.remove(); hideTip(host);
    var w = host.clientWidth; return el(host, 'svg', { viewBox: '0 0 ' + w + ' ' + h, height: h, role: 'img', 'aria-label': host.dataset.label });
  }
  /* one listener for a whole grid: find the cell under the pointer */
  function hover(svg, host, find) {
    var on = function (e) { var r = svg.getBoundingClientRect(), f = find(e.clientX - r.left, e.clientY - r.top); if (f) tip(host, f[0], f[1], f[2]); else hideTip(host); };
    svg.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') on(e); }); svg.addEventListener('click', on);
    svg.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') hideTip(host); });
  }

  /* ---- every day of one year ---- */
  var pick = $('#pick');
  FULL.slice().reverse().forEach(function (y) { var o = document.createElement('option'); o.value = o.textContent = y; pick.appendChild(o); });
  pick.addEventListener('change', function () { stop(); chartDays(); setYear(+pick.value, false); });
  function chartDays() {
    var host = $('#c-days'), y = +pick.value, w = host.clientWidth, L = AR ? 58 : 38, c = (w - L) / 31, rowH = Math.max(c, 16), top = 22, g = c > 20 ? 3 : 1.5;
    var s = board(host, top + rowH * 12 + 2);
    [1, 5, 10, 15, 20, 25, 31].forEach(function (k) { el(s, 'text', { x: L + (k - .5) * c, y: 12, 'text-anchor': 'middle' }, k); });
    C[y].forEach(function (days, m) {
      el(s, 'text', { x: L - 8, y: top + rowH * (m + .5) + 4.5, 'text-anchor': 'end' }, SHORT[m]);
      days.forEach(function (v, k) { el(s, 'rect', { x: L + k * c + g / 2, y: top + rowH * m + g / 2, width: c - g, height: rowH - g, rx: Math.min(4, c * .2), fill: ramp(v / 125) }); });
    });
    $('#d-year').textContent = y; $('#d-count').textContent = T.days(sum(H[y]));
    hover(s, host, function (px, py) {
      var k = Math.floor((px - L) / c), m = Math.floor((py - top) / rowH), v = C[y][m] && C[y][m][k];
      if (v === undefined || k < 0) return null;
      return [L + (k + .5) * c, top + rowH * m, '<b>' + (k + 1) + ' ' + MONTHS[m] + ' ' + y + '</b><br>' + T.depth + ': ' + (v / 100).toFixed(2) + (v >= HAZY ? (AR ? '، ' : ', ') + (v >= 100 ? T.very : T.hazy) : '')];
    });
  }

  /* ---- every month since 2001: years across on a wide screen, years down on a phone ---- */
  function chartMonths() {
    var host = $('#c-months'), w = host.clientWidth, wide = w > 700, n = ALL.length, s, L, c, r, top, X, Yy;
    if (wide) { L = AR ? 64 : 42; c = (w - L) / n; r = 30; top = 26; s = board(host, top + r * 12 + 26); X = function (j) { return L + j * c; }; Yy = function (m) { return top + m * r; }; }
    else { L = 44; c = (w - L) / 12; r = 21; top = 24; s = board(host, top + r * n + 4); X = function (j, m) { return L + m * c; }; Yy = function (m, j) { return top + j * r; }; }
    MONTHS.forEach(function (_, m) {
      if (wide) el(s, 'text', { x: L - 8, y: top + r * (m + .5) + 4.5, 'text-anchor': 'end' }, SHORT[m]);
      else el(s, 'text', { x: L + (m + .5) * c, y: 14, 'text-anchor': 'middle' }, AR ? m + 1 : SHORT[m]);
    });
    ALL.forEach(function (y, j) {
      if (wide) { if (y % 5 === 0 || !j) el(s, 'text', { x: X(j) + c / 2, y: top + r * 12 + 19, 'text-anchor': 'middle' }, y); }
      else if (y % 5 === 0 || !j || y === ALL[n - 1]) el(s, 'text', { x: L - 8, y: Yy(0, j) + r / 2 + 4.5, 'text-anchor': 'end' }, y);
      H[y].forEach(function (k, m) {
        if (k === null) return;
        var x = X(j, m), t = Yy(m, j);
        el(s, 'rect', { x: x + 1.5, y: t + 1.5, width: c - 3, height: r - 3, rx: 3, fill: ramp(k / 31) });
        if (k >= 25) el(s, 'text', { x: x + c / 2, y: t + r / 2 + 4.5, 'text-anchor': 'middle', 'class': 'in' }, k);
      });
    });
    /* the step from March to April 2022 */
    var q = ALL.indexOf(NEW), a = D.change[1] - 1, path = wide ? 'M' + X(q + 1) + ' ' + (top - 5) + 'V' + Yy(a) + 'H' + X(q) + 'V' + (Yy(12) + 4) : 'M' + (L - 4) + ' ' + Yy(0, q + 1) + 'H' + X(0, a) + 'V' + Yy(0, q) + 'H' + w;
    el(s, 'path', { d: path, fill: 'none', stroke: 'var(--bg)', 'stroke-width': 5 }); el(s, 'path', { d: path, fill: 'none', stroke: 'var(--text)', 'stroke-width': 1.8 });
    if (wide) el(s, 'text', { x: X(q + 1) - 7, y: 14, 'text-anchor': 'end', 'class': 'v' }, own(T.change));
    hover(s, host, function (px, py) {
      var j = wide ? Math.floor((px - L) / c) : Math.floor((py - top) / r), m = wide ? Math.floor((py - top) / r) : Math.floor((px - L) / c), y = ALL[j];
      if (!y || m < 0 || m > 11 || H[y][m] === null) return null;
      return [X(j, m) + c / 2, Yy(m, j), '<b>' + MONTHS[m] + ' ' + y + '</b><br>' + (AR ? T.ofHaze + ': ' + H[y][m] : H[y][m] + ' ' + T.ofHaze + (H[y][m] === 1 ? ' day' : ' days'))];
    });
  }

  /* ---- dust days at the airport ---- */
  function chartAirport() {
    var host = $('#c-airport'), wide = host.clientWidth > 640, h = wide ? 360 : 290, s = board(host, h), w = host.clientWidth;
    var a = D.airport, y0 = a[0].year, y1 = a[a.length - 1].year, L = 36, top = 28, bot = h - 28, band = (w - L) / (y1 - y0 + 1), bw = Math.min(24, band * .72);
    var x = function (y) { return L + band * (y - y0 + .5); }, Y = function (k) { return bot - (bot - top) * k / 250; }, have = {};
    a.forEach(function (d) { have[d.year] = d; });
    var gap = []; for (var y = y0; y <= y1; y++) if (!have[y]) gap.push(y);
    if (gap.length) {
      var gx = x(gap[0]) - band / 2 + 1, gw = band * gap.length - 2;
      el(s, 'rect', { x: gx, y: top, width: gw, height: bot - top, fill: 'var(--card)', rx: 4 });
      var gt = el(s, 'text', { transform: 'translate(' + (gx + gw / 2 + 4.5) + ' ' + (bot - 10) + ') rotate(-90)' }, own(T.gap.join(' ')));
      gt.setAttribute('direction', AR ? 'rtl' : 'ltr'); if (AR) gt.setAttribute('text-anchor', 'end');
    }
    [0, 100, 200].forEach(function (k) { el(s, 'line', { x1: L, x2: w, y1: Y(k), y2: Y(k), stroke: k ? 'var(--line)' : 'var(--axis)' }); el(s, 'text', { x: L - 8, y: Y(k) + 4.5, 'text-anchor': 'end' }, k); });
    var max = a.reduce(function (p, d) { return d.dust > p.dust ? d : p; });
    a.forEach(function (d) {
      var l = x(d.year) - bw / 2, r = Math.min(4, bw / 3), t = Y(d.dust), m = Y(d.low);
      el(s, 'rect', { x: l, y: m, width: bw, height: bot - m, fill: 'var(--s2)' });
      el(s, 'path', { d: 'M' + l + ' ' + (m - 2) + 'V' + (t + r) + 'q0 ' + -r + ' ' + r + ' ' + -r + 'h' + (bw - 2 * r) + 'q' + r + ' 0 ' + r + ' ' + r + 'V' + (m - 2) + 'z', fill: 'var(--s1)' });
      if (d === max || d.year === 2024 && wide || d.year === y1) el(s, 'text', { x: d.year === y1 ? Math.min(x(y1), w - 13) : x(d.year), y: t - 8, 'text-anchor': 'middle', 'class': 'v' }, d.dust);
      if (d.year % 5 === 0 && (wide || d.year % 10)) el(s, 'text', { x: Math.min(x(d.year), w - 16), y: h - 8, 'text-anchor': 'middle' }, d.year);
    });
    hover(s, host, function (px) {
      var d = have[y0 + Math.floor((px - L) / band)]; if (!d) return null;
      return [x(d.year), Y(d.dust) - 16, '<b>' + d.year + '</b><br>' + T.air[0] + ': ' + d.low + '<br>' + T.air[1] + ': ' + (d.dust - d.low) + '<br>' + T.total + ': <b>' + d.dust + '</b>'];
    });
  }
  $('#legend').innerHTML = T.air.map(function (t, j) { return '<li><i style="background:var(--s' + (2 - j) + ')"></i>' + t + '</li>'; }).join('');
  $('#table tbody').innerHTML = D.months.map(function (d, m) { return '<tr><th scope="row">' + MONTHS[m] + '</th><td>' + Math.round(d.hazy) + '</td><td>' + d.dust + '</td><td>' + d.low + '</td><td>' + d.pm25 + '</td></tr>'; }).join('');

  function charts() { chartDays(); chartMonths(); chartAirport(); document.querySelectorAll('.ramp i').forEach(function (e) { e.style.background = 'linear-gradient(90deg,' + RAMP[mode()] + ')'; }); }
  $('#theme').addEventListener('click', function () {
    root.dataset.theme = mode() === 'dark' ? 'light' : 'dark'; try { localStorage.setItem('theme', root.dataset.theme); } catch (e) { }
    paintSky(sky); draw(); charts();
  });
  function all() { var r = Math.min(window.devicePixelRatio || 1, 3); W = Math.round(stage.clientWidth * r); cv.width = cv.height = W; place(); show(false); charts(); }
  var wait = 0, lastW = innerWidth;
  window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(wait); wait = setTimeout(all, 120); });
  all(); if (document.fonts) document.fonts.ready.then(charts);
})();
