/* See Harder audio player. Built into /assets/audio.js by tools/build-audio.py:
   edit tools/audio.json (the episodes) or this file, then run that script.
   Drops itself into <div class="sh-audio" data-audio="page"> as the page is read,
   so nothing below it moves. One audio element serves the whole page. */
(function () {
  var HOST = "https://seeharder-audio.esmrsky.workers.dev/", DATA = {"voice-and-calling":{"n":"Voice & Calling","e":[{"s":"called/part-1","t":"1. Is That Feeling Really God Speaking?","d":3468,"n":"Part 4 corrects a few things said here.","nr":"Часть 4 исправляет кое-что из сказанного здесь."},{"s":"called/part-2","t":"2. Why Finding Your Purpose Makes You Miserable","d":2295,"n":"The opening overstates the research: a calling does help once you can live it out.","nr":"Начало преувеличивает выводы исследований: призвание помогает, когда по нему можно жить."},{"s":"called/part-3","t":"3. Is Your Calling Just Unhealed Trauma?","d":2709},{"s":"called/part-4","t":"4. Setting the Record Straight","d":1500},{"s":"called/part-5","t":"5. The Voice in Scripture","d":3600},{"s":"called/part-6","t":"6. Presence Before Information","d":1555},{"s":"called/part-7","t":"7. How the Voice Actually Comes","d":2857},{"s":"called/part-8","t":"8. The Stranger’s Voice","d":2794}]},"unveiled":{"n":"Unveiled","e":[{"s":"unveiled/part-1","t":"1. Reading Scripture Through the Jesus Lens","d":2545},{"s":"unveiled/part-2","t":"2. The Myth of the Two-Sided God","d":3106},{"s":"unveiled/part-3","t":"3. Stop Earning What Is Already Finished","d":3576},{"s":"unveiled/part-4","t":"4. From Church Rules to God’s Voice","d":2308,"n":"On whether Jesus was hurt by people, Part 13 and the Hurt For page say it better.","nr":"О том, ранили ли Иисуса люди, точнее сказано в части 13 и на странице «Больно за тебя»."},{"s":"unveiled/part-5","t":"5. Two Sons, One Father","d":2298},{"s":"unveiled/part-6","t":"6. Staring at Sin, Looking at Jesus","d":2111},{"s":"unveiled/part-7","t":"7. Stuck, Comfortable, or Free","d":2080},{"s":"unveiled/part-9","t":"9. A Glossary of Love","d":2073},{"s":"unveiled/part-10","t":"10. Why Jesus Wept","d":2022},{"s":"unveiled/part-12","t":"12. Faith That Moves Mountains","d":1592,"n":"Luke 10:19 was said to the seventy-two, and Christians differ on where Paul’s thorn came from.","nr":"Слова из Луки 10:19 сказаны семидесяти двум ученикам, а о происхождении «жала» Павла христиане думают по-разному."},{"s":"unveiled/part-13","t":"13. Hurt For, Not Hurt By","d":1866},{"s":"unveiled/ru-1","t":"1. Почему Библия создаёт двух разных Богов","d":674,"r":1},{"s":"unveiled/ru-2","t":"2. Как переводы Библии создали двуликого Бога","d":950,"r":1},{"s":"unveiled/ru-3","t":"3. Почему мы пытаемся заслужить благодать","d":926,"r":1},{"s":"unveiled/ru-4","t":"4. Как перестать изучать Бога и услышать Его","d":1169,"r":1}]},"the-thread":{"n":"The Thread","e":[{"s":"the-thread/part-1","t":"1. Thirteen Threads That Point to Jesus","d":2459,"n":"The twenty loaves in 2 Kings 4 were Elisha’s, not Elijah’s.","nr":"Двадцать хлебов в 4 Царств 4 — это Елисей, а не Илия."},{"s":"the-thread/part-2","t":"2. Finding Jesus in Old Testament Shadows","d":4310,"n":"Joshua’s name as a picture of Jesus is a classic reading, not something the New Testament states.","nr":"Имя Иисуса Навина как образ Иисуса — классическое толкование, а не прямое утверждение Нового Завета."},{"s":"the-thread/part-3","t":"3. Updating Your Spiritual Operating System","d":3012}]},"firsthand":{"n":"Firsthand","e":[{"s":"firsthand/overview","t":"Stop Settling for Secondhand Faith","d":3262,"n":"“Trust in the Lord with all your heart” is Proverbs 3:5–6, not Colossians 3.","nr":"«Надейся на Господа всем сердцем твоим» — это Притчи 3:5–6, а не Колоссянам 3."}]},"pursue-or-wait":{"n":"Pursue or Wait","e":[{"s":"pursue-or-wait/overview","t":"When Someone You Love Walks Away","d":2885}]},"hurt-for":{"n":"Hurt For","e":[{"s":"hurt-for/overview","t":"God Hurts For You, Not By You","d":2943,"n":"Rejection and physical pain are neighbors in the brain, not the same thing, as the hosts correct later on.","nr":"Отвержение и физическая боль в мозге — соседи, а не одно и то же; позже ведущие это поправляют."}]},"father-inside-time/lesson-6":{"n":"Lesson 6","e":[{"s":"lessons/lesson-6","t":"Why God Calls Himself Jealous","d":3233,"n":"“Put off the old self” comes from Ephesians 4 and Colossians 3, not Romans 6.","nr":"Слова «отложить прежнего человека» — из Ефесянам 4 и Колоссянам 3, а не из Римлянам 6."}]},"father-inside-time/lesson-7":{"n":"Lesson 7","e":[{"s":"lessons/lesson-7","t":"Is God Love or a Consuming Fire?","d":2994,"n":"One line says God’s hands are “tied.” The class did not teach that.","nr":"В одном месте сказано, что у Бога «связаны руки». На занятии этому не учили."}]},"father-inside-time/lesson-8":{"n":"Lesson 8","e":[{"s":"lessons/lesson-8","t":"Why God Breaks the Ten Commandments","d":1229,"n":"The commandment forbids murder, and God never murders. The healing numbers are one person’s own account.","nr":"Заповедь запрещает убийство, а Бог не убийца. Числа об исцелениях — личный рассказ одного человека."}]}};
  var me = document.currentScript, box = me && me.previousElementSibling;
  if (!box || !box.classList.contains('sh-audio')) return;
  var RU = /^ru/i.test(document.documentElement.lang || ''), P = DATA[box.getAttribute('data-audio')];
  if (!P) { box.hidden = true; return; }
  var eps = P.e.filter(function (x) { return !x.r; });
  if (RU) eps = P.e.filter(function (x) { return x.r; }).concat(eps);
  if (!eps.length) { box.hidden = true; return; }
  var T = RU ? { l: 'Слушать', all: 'Все выпуски', play: 'Слушать', pause: 'Пауза', rate: 'Скорость', seek: 'Перемотка', en: 'на английском', min: 'мин', h: 'ч', err: 'Не удалось загрузить. Проверь соединение и попробуй ещё раз.',
      about: 'Сделано в Gemini Notebook по тем же источникам, что и эта страница. Голоса созданы ИИ, и кое в чём они ошибаются. Если аудио и страница расходятся, верь странице.' }
    : { l: 'Listen', all: 'All episodes', play: 'Play', pause: 'Pause', rate: 'Speed', seek: 'Seek', en: '', min: 'min', h: 'h', err: 'That didn’t load. Check your connection and try again.',
      about: 'Made with Gemini Notebook from the same sources as this page. The voices are AI, and they get some things wrong. Where the audio and the page differ, trust the page.' };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var mins = function (s) { var m = Math.max(1, Math.round(s / 60)); return m < 60 ? m + ' ' + T.min : Math.floor(m / 60) + ' ' + T.h + (m % 60 ? ' ' + m % 60 + ' ' + T.min : ''); };
  var clock = function (t) { t = Math.max(0, Math.floor(t || 0)); var h = Math.floor(t / 3600), m = Math.floor(t % 3600 / 60), s = ('0' + t % 60).slice(-2); return h ? h + ':' + ('0' + m).slice(-2) + ':' + s : m + ':' + s; };
  var PLAY = '<svg class="sha-i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 5.4v13.2a.6.6 0 0 0 .92.5l10.2-6.6a.6.6 0 0 0 0-1L9.42 4.9a.6.6 0 0 0-.92.5z"/></svg>',
      PAUSE = '<svg class="sha-i-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h3.4v14H7zM13.6 5H17v14h-3.4z"/></svg>';
  var note = function (x) { var n = RU ? x.nr : x.n; return n ? '<span class="sha-note">' + esc(n) + '</span>' : ''; };
  var total = eps.reduce(function (a, x) { return a + x.d; }, 0), many = eps.length > 1, id = 'sha-' + box.getAttribute('data-audio').replace(/\W/g, '-');
  box.setAttribute('role', 'region'); box.setAttribute('aria-label', T.l);
  box.innerHTML = '<div class="sha-box"><div class="sha-now"><button class="sha-play" type="button">' + PLAY + PAUSE + '</button>' +
    '<div><span class="sha-k"></span><span class="sha-t"></span></div><button class="sha-rate" type="button" aria-label="' + T.rate + '">1×</button>' +
    '<div class="sha-bar"><input class="sha-seek" type="range" min="0" max="1000" step="1" value="0" aria-label="' + T.seek + '"><span class="sha-time"></span></div></div>' +
    (many ? '<div class="sha-more"><button class="sha-toggle" type="button" aria-expanded="false" aria-controls="' + id + '"><span>' + T.all + ' · ' + eps.length + ' · ' + mins(total) + '</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9.5 6 6 6-6"/></svg></button>' +
      '<div class="sha-fold" id="' + id + '"><div><ol>' + eps.map(function (x, i) { return '<li><button class="sha-ep" type="button" data-i="' + i + '">' + '<span>' + PLAY + PAUSE + '</span><span>' + esc(x.t) + (RU && !x.r ? ' <span lang="ru">(' + T.en + ')</span>' : '') + note(x) + '</span><span class="sha-d">' + mins(x.d) + '</span></button></li>'; }).join('') + '</ol></div></div></div>' : '') +
    '</div><p class="sha-about">' + (many ? '' : (function () { var n = RU ? eps[0].nr : eps[0].n; return n ? esc(n) + ' ' : ''; })()) + T.about + '</p>';
  var $ = function (s) { return box.querySelector(s); }, now = $('.sha-now'), play = $('.sha-play'), seek = $('.sha-seek'), time = $('.sha-time'), rate = $('.sha-rate'), rows = [].slice.call(box.querySelectorAll('.sha-ep'));
  var A = null, cur = 0, drag = false, rates = [1, 1.25, 1.5, 1.75, 2, .75], ri = 0, KEY = 'seeharder-audio', saved = {}, want = 0;
  try { saved = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) {}
  var dur = function () { return A && isFinite(A.duration) && A.duration ? A.duration : eps[cur].d; }, at = function () { return A ? (want || A.currentTime) : (saved[eps[cur].s] || 0); };
  var paint = function () { var d = dur(), t = at(); if (!drag) { seek.value = d ? Math.round(t / d * 1000) : 0; time.textContent = clock(t) + ' / ' + clock(d); } seek.style.setProperty('--p', seek.value / 10 + '%'); seek.setAttribute('aria-valuetext', clock(t)); };
  var show = function () {
    var x = eps[cur], on = !!A && !A.paused;
    now.classList.toggle('is-on', on); play.setAttribute('aria-label', (on ? T.pause : T.play) + ': ' + x.t);
    $('.sha-k').textContent = T.l + ' · ' + mins(x.d) + (RU && !x.r ? ' · ' + T.en : ''); $('.sha-t').textContent = x.t;
    rows.forEach(function (r, i) { r.classList.toggle('is-current', i === cur); r.classList.toggle('is-on', on && i === cur); if (i === cur) r.setAttribute('aria-current', 'true'); else r.removeAttribute('aria-current'); });
  };
  var keep = function () { if (!A) return; var t = A.currentTime, d = dur(); if (t > 15 && t < d - 20) saved[eps[cur].s] = Math.floor(t); else delete saved[eps[cur].s]; try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {} };
  var start = function () { var p = A.play(); if (p && p.catch) p.catch(function () { show(); }); };
  var load = function () {
    if (!A) {
      A = new Audio(); A.preload = 'metadata';
      ['play', 'pause'].forEach(function (v) { A.addEventListener(v, show); });
      A.addEventListener('pause', keep); A.addEventListener('timeupdate', function () { paint(); if (Math.floor(A.currentTime) % 10 === 0) keep(); });
      A.addEventListener('loadedmetadata', function () { if (want) { A.currentTime = want; want = 0; } paint(); });
      A.addEventListener('ended', function () { keep(); if (cur < eps.length - 1) go(cur + 1); });
      A.addEventListener('error', function () { time.textContent = ''; $('.sha-k').textContent = T.err; now.classList.remove('is-on'); });
      window.addEventListener('pagehide', keep);
    }
    want = saved[eps[cur].s] || 0; A.src = HOST + eps[cur].s + '.m4a'; A.defaultPlaybackRate = A.playbackRate = rates[ri];
    if ('mediaSession' in navigator) { try { navigator.mediaSession.metadata = new MediaMetadata({ title: eps[cur].t, artist: P.n, album: 'See Harder' }); navigator.mediaSession.setActionHandler('seekbackward', function () { A.currentTime = Math.max(0, A.currentTime - 15); }); navigator.mediaSession.setActionHandler('seekforward', function () { A.currentTime = Math.min(dur(), A.currentTime + 30); }); } catch (e) {} }
  };
  var go = function (i) { if (A && i === cur && A.src) { if (A.paused) start(); else A.pause(); return; } if (A) keep(); cur = i; load(); show(); paint(); start(); };
  play.addEventListener('click', function () { go(cur); });
  rows.forEach(function (r, i) { r.addEventListener('click', function () { go(i); }); });
  rate.addEventListener('click', function () { ri = (ri + 1) % rates.length; rate.textContent = String(rates[ri]).replace('0.', '.') + '×'; rate.setAttribute('aria-label', T.rate + ' ' + rates[ri] + '×'); if (A) A.defaultPlaybackRate = A.playbackRate = rates[ri]; });
  seek.addEventListener('input', function () { drag = true; seek.style.setProperty('--p', seek.value / 10 + '%'); time.textContent = clock(seek.value / 1000 * dur()) + ' / ' + clock(dur()); });
  seek.addEventListener('change', function () { drag = false; var t = seek.value / 1000 * dur(); if (A && A.readyState > 0) A.currentTime = t; else if (A) want = t; else saved[eps[cur].s] = t; paint(); });
  if (many) $('.sha-toggle').addEventListener('click', function () { var o = this.getAttribute('aria-expanded') !== 'true'; this.setAttribute('aria-expanded', o); $('.sha-fold').classList.toggle('open', o); });
  show(); paint();
})();
