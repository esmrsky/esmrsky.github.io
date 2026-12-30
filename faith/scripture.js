/* ============================================================
   FAITH — scripture system
   Ported from the-thread (See Harder): the See Harder scripture worker
   (YouVersion) for NIV and TPT, bolls.life for NASB/NKJV/NLT,
   hover verse pop-ups, a click-to-open passage dialog, and a
   translation picker. Default version: NIV.
   ============================================================ */
(function () {
  'use strict';

  /* The generated Russian page (/faith/ru/) carries <html data-lang="ru">. There the picker
     offers НРП and СП from bolls.life, references are written the Russian way (Ин. 3:16,
     4 Цар. 5:14, psalms by the Septuagint count), and every line of chrome follows the page. */
  var RU = document.documentElement.getAttribute('data-lang') === 'ru';
  function tr(en, ru) { return RU ? ru : en; }

  var BG = 'https://www.biblegateway.com/passage/?search=';

  /* One table for every book: the link regex, parseReference's book ids,
     and the dialog's full names all stay in step. */
  var BOOKS = [
    { id: 1, full: 'Genesis', names: ['Gen', 'Genesis'] },
    { id: 2, full: 'Exodus', names: ['Ex', 'Exod', 'Exodus'] },
    { id: 3, full: 'Leviticus', names: ['Lev', 'Leviticus'] },
    { id: 4, full: 'Numbers', names: ['Num', 'Numbers'] },
    { id: 5, full: 'Deuteronomy', names: ['Deut', 'Deuteronomy'] },
    { id: 6, full: 'Joshua', names: ['Josh', 'Joshua'] },
    { id: 7, full: 'Judges', names: ['Judg', 'Judges'] },
    { id: 8, full: 'Ruth', names: ['Ruth'] },
    { id: 9, full: '1 Samuel', n: 1, names: ['Sam', 'Samuel'] },
    { id: 10, full: '2 Samuel', n: 2, names: ['Sam', 'Samuel'] },
    { id: 11, full: '1 Kings', n: 1, names: ['Kings'] },
    { id: 12, full: '2 Kings', n: 2, names: ['Kings'] },
    { id: 13, full: '1 Chronicles', n: 1, names: ['Chr', 'Chronicles'] },
    { id: 14, full: '2 Chronicles', n: 2, names: ['Chr', 'Chronicles'] },
    { id: 15, full: 'Ezra', names: ['Ezra'] },
    { id: 16, full: 'Nehemiah', names: ['Neh', 'Nehemiah'] },
    { id: 17, full: 'Esther', names: ['Esth', 'Esther'] },
    { id: 18, full: 'Job', names: ['Job'] },
    { id: 19, full: 'Psalms', names: ['Ps', 'Psalm', 'Psalms'] },
    { id: 20, full: 'Proverbs', names: ['Prov', 'Proverbs'] },
    { id: 21, full: 'Ecclesiastes', names: ['Eccl', 'Ecclesiastes'] },
    { id: 22, full: 'Song of Songs', names: ['Song'] },
    { id: 23, full: 'Isaiah', names: ['Isa', 'Isaiah'] },
    { id: 24, full: 'Jeremiah', names: ['Jer', 'Jeremiah'] },
    { id: 25, full: 'Lamentations', names: ['Lam', 'Lamentations'] },
    { id: 26, full: 'Ezekiel', names: ['Ezek', 'Ezekiel'] },
    { id: 27, full: 'Daniel', names: ['Dan', 'Daniel'] },
    { id: 28, full: 'Hosea', names: ['Hos', 'Hosea'] },
    { id: 29, full: 'Joel', names: ['Joel'] },
    { id: 30, full: 'Amos', names: ['Amos'] },
    { id: 31, full: 'Obadiah', names: ['Obad', 'Obadiah'] },
    { id: 32, full: 'Jonah', names: ['Jonah'] },
    { id: 33, full: 'Micah', names: ['Mic', 'Micah'] },
    { id: 34, full: 'Nahum', names: ['Nah', 'Nahum'] },
    { id: 35, full: 'Habakkuk', names: ['Hab', 'Habakkuk'] },
    { id: 36, full: 'Zephaniah', names: ['Zeph', 'Zephaniah'] },
    { id: 37, full: 'Haggai', names: ['Hag', 'Haggai'] },
    { id: 38, full: 'Zechariah', names: ['Zech', 'Zechariah'] },
    { id: 39, full: 'Malachi', names: ['Mal', 'Malachi'] },
    { id: 40, full: 'Matthew', names: ['Matt', 'Matthew'] },
    { id: 41, full: 'Mark', names: ['Mark'] },
    { id: 42, full: 'Luke', names: ['Luke'] },
    { id: 43, full: 'John', names: ['John'] },
    { id: 44, full: 'Acts', names: ['Acts'] },
    { id: 45, full: 'Romans', names: ['Rom', 'Romans'] },
    { id: 46, full: '1 Corinthians', n: 1, names: ['Cor', 'Corinthians'] },
    { id: 47, full: '2 Corinthians', n: 2, names: ['Cor', 'Corinthians'] },
    { id: 48, full: 'Galatians', names: ['Gal', 'Galatians'] },
    { id: 49, full: 'Ephesians', names: ['Eph', 'Ephesians'] },
    { id: 50, full: 'Philippians', names: ['Phil', 'Philippians'] },
    { id: 51, full: 'Colossians', names: ['Col', 'Colossians'] },
    { id: 52, full: '1 Thessalonians', n: 1, names: ['Thess', 'Thessalonians'] },
    { id: 53, full: '2 Thessalonians', n: 2, names: ['Thess', 'Thessalonians'] },
    { id: 54, full: '1 Timothy', n: 1, names: ['Tim', 'Timothy'] },
    { id: 55, full: '2 Timothy', n: 2, names: ['Tim', 'Timothy'] },
    { id: 56, full: 'Titus', names: ['Titus'] },
    { id: 57, full: 'Philemon', names: ['Philem', 'Philemon'] },
    { id: 58, full: 'Hebrews', names: ['Heb', 'Hebrews'] },
    { id: 59, full: 'James', names: ['Jas', 'James'] },
    { id: 60, full: '1 Peter', n: 1, names: ['Pet', 'Peter'] },
    { id: 61, full: '2 Peter', n: 2, names: ['Pet', 'Peter'] },
    { id: 62, full: '1 John', n: 1, names: ['John'] },
    { id: 63, full: '2 John', n: 2, names: ['John'] },
    { id: 64, full: '3 John', n: 3, names: ['John'] },
    { id: 65, full: 'Jude', names: ['Jude'] },
    { id: 66, full: 'Revelation', names: ['Rev', 'Revelation'] }
  ];

  var BOOK_BY_NAME = {};
  var BOOK_FULL_BY_ID = {};
  BOOKS.forEach(function (b) {
    BOOK_FULL_BY_ID[b.id] = b.full;
    b.names.forEach(function (name) {
      var slot = BOOK_BY_NAME[name] || (BOOK_BY_NAME[name] = {});
      slot[b.n || 0] = b.id;
    });
  });

  /* Longest name first so "Isaiah 53" matches as Isaiah rather than "Isa". */
  var BOOK_NAME_PATTERN = Array.from(new Set(BOOKS.reduce(function (acc, b) { return acc.concat(b.names); }, [])))
    .sort(function (a, b) { return b.length - a.length; }).join('|');
  var REF_RE = new RegExp(
    '\\b((?:[123]\\s)?(?:' + BOOK_NAME_PATTERN + ')\\s\\d+(?::\\d+(?:[-–]\\d+(?::\\d+)?)?(?:,\\s?\\d+(?:[-–]\\d+)?)*)?)', 'g');

  /* Russian names, by book id: [full name for the dialog title, abbreviations...]. Russian
     counts Samuel and Kings as 1-4 Царств, so those carry their own volume number (rn). */
  var RU_BOOKS = [
    [1, 'Бытие', 'Быт', 'Бытие'], [2, 'Исход', 'Исх', 'Исход'], [3, 'Левит', 'Лев', 'Левит'],
    [4, 'Числа', 'Чис', 'Числа'], [5, 'Второзаконие', 'Втор', 'Второзаконие'], [6, 'Иисус Навин', 'Нав'],
    [7, 'Судьи', 'Суд', 'Судей'], [8, 'Руфь', 'Руфь'], [9, 'Царств', 'Цар', 'Царств', 1], [10, 'Царств', 'Цар', 'Царств', 2],
    [11, 'Царств', 'Цар', 'Царств', 3], [12, 'Царств', 'Цар', 'Царств', 4], [13, 'Паралипоменон', 'Пар', 'Паралипоменон', 1],
    [14, 'Паралипоменон', 'Пар', 'Паралипоменон', 2], [15, 'Ездра', 'Езд', 'Ездры'], [16, 'Неемия', 'Неем', 'Неемии'],
    [17, 'Есфирь', 'Есф', 'Есфирь'], [18, 'Иов', 'Иов', 'Иова'], [19, 'Псалтирь', 'Пс', 'Псалом', 'Псалтирь'],
    [20, 'Притчи', 'Притч', 'Притчи'], [21, 'Екклесиаст', 'Еккл', 'Екк', 'Екклесиаст'], [22, 'Песнь Песней', 'Песн'],
    [23, 'Исаия', 'Ис', 'Исаия'], [24, 'Иеремия', 'Иер', 'Иеремия'], [25, 'Плач Иеремии', 'Плач'],
    [26, 'Иезекииль', 'Иез', 'Иезекииль'], [27, 'Даниил', 'Дан', 'Даниил'], [28, 'Осия', 'Ос', 'Осия'],
    [29, 'Иоиль', 'Иоиль'], [30, 'Амос', 'Ам', 'Амос'], [31, 'Авдий', 'Авд', 'Авдия'], [32, 'Иона', 'Иона', 'Ионы'],
    [33, 'Михей', 'Мих', 'Михей'], [34, 'Наум', 'Наум'], [35, 'Аввакум', 'Авв', 'Аввакум'], [36, 'Софония', 'Соф', 'Софония'],
    [37, 'Аггей', 'Агг', 'Аггей'], [38, 'Захария', 'Зах', 'Захария'], [39, 'Малахия', 'Мал', 'Малахия'],
    [40, 'От Матфея', 'Мф', 'Матфея'], [41, 'От Марка', 'Мк', 'Марка'], [42, 'От Луки', 'Лк', 'Луки'],
    [43, 'От Иоанна', 'Ин', 'Иоанна'], [44, 'Деяния', 'Деян', 'Деяния'], [45, 'Римлянам', 'Рим', 'Римлянам'],
    [46, 'Коринфянам', 'Кор', 'Коринфянам', 1], [47, 'Коринфянам', 'Кор', 'Коринфянам', 2], [48, 'Галатам', 'Гал', 'Галатам'],
    [49, 'Ефесянам', 'Еф', 'Ефесянам'], [50, 'Филиппийцам', 'Флп', 'Филиппийцам'], [51, 'Колоссянам', 'Кол', 'Колоссянам'],
    [52, 'Фессалоникийцам', 'Фес', 'Фессалоникийцам', 1], [53, 'Фессалоникийцам', 'Фес', 'Фессалоникийцам', 2],
    [54, 'Тимофею', 'Тим', 'Тимофею', 1], [55, 'Тимофею', 'Тим', 'Тимофею', 2], [56, 'Титу', 'Тит', 'Титу'],
    [57, 'Филимону', 'Флм', 'Филимону'], [58, 'Евреям', 'Евр', 'Евреям'], [59, 'Иакова', 'Иак', 'Иакова'],
    [60, 'Петра', 'Пет', 'Петра', 1], [61, 'Петра', 'Пет', 'Петра', 2], [62, 'Иоанна', 'Ин', 'Иоанна', 1],
    [63, 'Иоанна', 'Ин', 'Иоанна', 2], [64, 'Иоанна', 'Ин', 'Иоанна', 3], [65, 'Иуды', 'Иуд', 'Иуды'],
    [66, 'Откровение', 'Откр', 'Откровение']
  ];
  var RU_BY_NAME = {};
  var RU_FULL_BY_ID = {};
  RU_BOOKS.forEach(function (b) {
    var vol = typeof b[b.length - 1] === 'number' ? b[b.length - 1] : 0;
    var names = b.slice(2).filter(function (x) { return typeof x === 'string'; });
    RU_FULL_BY_ID[b[0]] = (vol ? vol + ' ' : '') + b[1];
    names.forEach(function (name) { (RU_BY_NAME[name] || (RU_BY_NAME[name] = {}))[vol] = b[0]; });
  });
  var RU_NAME_PATTERN = Object.keys(RU_BY_NAME).sort(function (a, b) { return b.length - a.length; }).join('|');
  /* Cyrillic has no \b in a non-unicode regex, so a lookbehind keeps «Ин» out of the middle of a word. */
  if (RU) REF_RE = new RegExp(
    '(?<![А-Яа-яЁёA-Za-z0-9])((?:[1-4]\\s)?(?:' + RU_NAME_PATTERN + ')\\.?\\s\\d+(?::\\d+(?:[-–]\\d+(?::\\d+)?)?(?:,\\s?\\d+(?:[-–]\\d+)?)*)?)', 'g');
  var RU_PARSE_RE = new RegExp('^([1-4])?\\s?(' + RU_NAME_PATTERN + ')\\.?\\s(\\d+)(?::(\\d+)(?:-(\\d+))?)?');
  /* Books with one chapter: «Иуд. 9» is a verse, not a chapter. */
  var ONE_CHAPTER = { 31: 1, 57: 1, 63: 1, 64: 1, 65: 1 };

  /* The running-text slots keep their English reference (data-verse="Numbers 13:33") on both
     pages. bolls numbers НРП and СП the Russian way, which differs from the English in a few
     places; these are the slots on /faith/ where it does, each checked by reading the verse. */
  var RU_SLOT_MAP = { 'Psalm 107:20': 'Psalm 106:20', 'Numbers 13:33': 'Numbers 13:34', 'Numbers 13:30': 'Numbers 13:31' };
  function slotRef(ref) { return RU && RU_SLOT_MAP[ref] ? RU_SLOT_MAP[ref] : ref; }

  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* fine */ } }


  /* ---------- versions ---------- */
  var VERSIONS = RU ? [
    { code: 'NRT', label: 'НРП', full: 'Новый русский перевод', bg: 'NRT' },
    { code: 'SYNOD', label: 'СП', full: 'Синодальный перевод', bg: 'RUSV' }
  ] : [
    { code: 'NIV', full: 'New International Version' },
    { code: 'NASB', full: 'New American Standard' },
    { code: 'NKJV', full: 'New King James Version' },
    { code: 'NLT', full: 'New Living Translation' },
    { code: 'TPT', full: 'The Passion Translation' }
  ];
  var ACTIVE_VERSION = RU ? 'NRT' : 'NIV';
  /* Its own key on the Russian page, so neither language overwrites the other's choice. */
  var VERSION_KEY = RU ? 'faith-version-ru' : 'faith-version';
  function versionOf(code) {
    for (var i = 0; i < VERSIONS.length; i++) if (VERSIONS[i].code === code) return VERSIONS[i];
    return null;
  }
  /* What a reader sees: «НРП» rather than bolls.life's code NRT. */
  function versionLabel(code) { var v = versionOf(code); return v ? (v.label || v.code) : code; }
  function getVersion() { return ACTIVE_VERSION; }
  function applyVersion(code) {
    if (!VERSIONS.some(function (v) { return v.code === code; })) return;
    ACTIVE_VERSION = code;
    lsSet(VERSION_KEY, code);
    document.querySelectorAll('.verpick-val').forEach(function (val) { val.textContent = versionLabel(code); });
    document.querySelectorAll('.verpick-opt').forEach(function (o) { o.setAttribute('aria-selected', String(o.dataset.v === code)); });
  }

  function versionMenuHtml(heading) {
    return '<span class="verpick-head">' + heading + '</span>' +
      VERSIONS.map(function (v) {
        return '<button class="verpick-opt" type="button" role="option" data-v="' + v.code + '"' +
          ' title="' + v.full + '" aria-label="' + v.full + '"' +
          ' aria-selected="' + (v.code === ACTIVE_VERSION) + '">' +
          '<span class="code">' + (v.label || v.code) + '</span><span class="full">' + v.full + '</span></button>';
      }).join('');
  }

  function wireVersionPicker(wrap, onChoose) {
    var btn = wrap && wrap.querySelector('.verpick-btn');
    var menu = wrap && wrap.querySelector('.verpick-menu');
    var val = wrap && wrap.querySelector('.verpick-val');
    if (!wrap || !btn || !menu || !val) return null;

    val.textContent = versionLabel(ACTIVE_VERSION);
    var opts = function () { return Array.from(menu.querySelectorAll('.verpick-opt')); };
    var close = function () {
      wrap.classList.remove('open');
      btn.setAttribute('aria-expanded', 'false');
      menu.hidden = true;
      opts().forEach(function (o) { o.classList.remove('cursor'); });
    };
    var open = function () {
      wrap.classList.add('open');
      btn.setAttribute('aria-expanded', 'true');
      menu.hidden = false;
      var sel = menu.querySelector('[aria-selected="true"]') || opts()[0];
      if (sel) sel.classList.add('cursor');
    };
    var choose = function (code) {
      applyVersion(code);
      close();
      if (onChoose) onChoose(code);
      btn.focus();
    };
    var moveCursor = function (step) {
      var list = opts();
      var i = list.findIndex(function (o) { return o.classList.contains('cursor'); });
      var next = list[Math.max(0, Math.min(list.length - 1, (i < 0 ? 0 : i + step)))];
      list.forEach(function (o) { o.classList.remove('cursor'); });
      if (next) next.classList.add('cursor');
    };

    btn.addEventListener('click', function (ev) {
      ev.stopPropagation();
      menu.hidden ? open() : close();
    });
    menu.addEventListener('click', function (ev) {
      var opt = ev.target.closest('.verpick-opt');
      if (opt) choose(opt.dataset.v);
    });
    document.addEventListener('click', function (ev) {
      if (!menu.hidden && !wrap.contains(ev.target)) close();
    });
    wrap.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && !menu.hidden) { ev.preventDefault(); close(); btn.focus(); return; }
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
        ev.preventDefault();
        if (menu.hidden) { open(); return; }
        moveCursor(ev.key === 'ArrowDown' ? 1 : -1);
        return;
      }
      if ((ev.key === 'Enter' || ev.key === ' ') && !menu.hidden) {
        var cur = menu.querySelector('.verpick-opt.cursor');
        if (cur) { ev.preventDefault(); choose(cur.dataset.v); }
      }
    });
    return { close: close };
  }

  /* ---------- reference parsing & auto-linking ---------- */
  function parseReference(refStr) {
    var clean = refStr.replace(/–/g, '-').trim();
    if (/[А-Яа-яЁё]/.test(clean)) return parseRuReference(clean);
    var match = clean.match(/^([123]\s)?([A-Za-z]+)\s(\d+)(?::(\d+)(?:[-](\d+))?)?/);
    if (!match) return null;
    var numPrefix = match[1] ? match[1].trim() : '';
    var name = match[2];
    var chapter = parseInt(match[3], 10);
    var verseStart = match[4] ? parseInt(match[4], 10) : null;
    var verseEnd = match[5] ? parseInt(match[5], 10) : null;
    var slot = BOOK_BY_NAME[name];
    if (!slot) return null;
    var num = numPrefix ? parseInt(numPrefix, 10) : 0;
    var bookId = slot[num] !== undefined ? slot[num]
      : slot[0] !== undefined ? slot[0]
        : slot[1];
    if (!bookId) return null;
    return { bookId: bookId, chapter: chapter, verseStart: verseStart, verseEnd: verseEnd };
  }

  /* A Cyrillic reference is already in the Russian numbering bolls uses for НРП and СП. */
  function parseRuReference(clean) {
    var m = clean.match(RU_PARSE_RE);
    if (!m) return null;
    var slot = RU_BY_NAME[m[2]];
    if (!slot) return null;
    var num = m[1] ? parseInt(m[1], 10) : 0;
    var bookId = slot[num] !== undefined ? slot[num] : slot[0] !== undefined ? slot[0] : slot[Object.keys(slot)[0]];
    if (!bookId) return null;
    var first = parseInt(m[3], 10);
    if (ONE_CHAPTER[bookId] && !m[4]) return { bookId: bookId, chapter: 1, verseStart: first, verseEnd: null };
    return {
      bookId: bookId,
      chapter: first,
      verseStart: m[4] ? parseInt(m[4], 10) : null,
      verseEnd: m[5] ? parseInt(m[5], 10) : null
    };
  }

  function formatReferenceTitle(refStr) {
    var parsed = parseReference(refStr);
    var full = parsed && (RU ? RU_FULL_BY_ID : BOOK_FULL_BY_ID)[parsed.bookId];
    if (!full) return refStr;
    var out = full + ' ' + parsed.chapter;
    if (parsed.verseStart !== null) {
      out += ':' + parsed.verseStart;
      if (parsed.verseEnd !== null && parsed.verseEnd !== parsed.verseStart) out += '–' + parsed.verseEnd;
    }
    return out;
  }

  function splitReferenceGroup(refs) {
    var parts = String(refs).split(/\s*;\s*/).filter(Boolean);
    var lastBook = '';
    var expanded = [];
    parts.forEach(function (part) {
      var book = part.match(/^((?:[1-4]\s)?[A-Za-zА-Яа-яЁё]+\.?)\s+\d/);
      if (book) lastBook = book[1];
      else if (lastBook && /^\d/.test(part)) part = lastBook + ' ' + part;
      var commaGroup = part.match(/^((?:[1-4]\s)?[A-Za-zА-Яа-яЁё]+\.?)\s+(\d+):(.+,.+)$/);
      if (commaGroup) {
        commaGroup[3].split(/\s*,\s*/).forEach(function (verse) { expanded.push(commaGroup[1] + ' ' + commaGroup[2] + ':' + verse); });
      } else {
        expanded.push(part);
      }
    });
    return expanded;
  }

  /* Bible Gateway takes English book names; on the Russian page it gets the Russian chapter
     and verse (its НРП and СП count the psalms the same way) and the picked version. */
  function bgHref(r) {
    if (!RU) return BG + encodeURIComponent(r);
    var p = parseReference(r);
    var v = versionOf(ACTIVE_VERSION);
    var ver = '&version=' + (v && v.bg ? v.bg : 'NRT');
    if (!p) return BG + encodeURIComponent(r) + ver;
    var q = BOOK_FULL_BY_ID[p.bookId] + ' ' + p.chapter +
      (p.verseStart !== null ? ':' + p.verseStart + (p.verseEnd !== null ? '-' + p.verseEnd : '') : '');
    return BG + encodeURIComponent(q) + ver;
  }
  function singleRefLink(r) {
    return '<a class="ref-link" target="_blank" rel="noopener" href="' + bgHref(r) + '" data-ref="' + r + '">' + r + '</a>';
  }
  function refLink(r) {
    return splitReferenceGroup(r).map(singleRefLink).join('<span class="ref-separator">; </span>');
  }
  function linkRefsHtml(html) { return html.replace(REF_RE, function (m) { return refLink(m); }); }

  /* Auto-link references in text nodes only, so attributes and existing links stay intact. */
  function autoLink(root) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (node) {
        if (!node.nodeValue || node.nodeValue.length < 6) return NodeFilter.FILTER_REJECT;
        var p = node.parentElement;
        if (!p || p.closest('a, script, style, .verse-tooltip, .verse-context-dialog, h1, .no-reflink, [data-verse]')) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var targets = [];
    var n;
    while ((n = walker.nextNode())) {
      REF_RE.lastIndex = 0;
      if (REF_RE.test(n.nodeValue)) targets.push(n);
    }
    targets.forEach(function (node) {
      var span = document.createElement('span');
      REF_RE.lastIndex = 0;
      span.innerHTML = node.nodeValue.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(REF_RE, function (m) { return refLink(m); });
      node.parentNode.replaceChild(span, node);
    });
    markWrittenOutRefs(root);
  }

  /* ---------- references whose verse is already on the page ----------
     A <cite> on this site always names a quotation printed directly above it — a verse-card
     or a pull-quote. Hovering that reference opened a pop-up containing the very words the
     reader was already looking at, which is the one case where the pop-up has nothing to add.
     Marked here rather than guessed at hover time, so the rule is stated once and the
     handlers stay simple. The CLICK is untouched: the passage AROUND the verse is genuinely
     more than what is printed, and that is what the dialog gives. */
  function markWrittenOutRefs(root) {
    /* .hero-ref is not a <cite> and .grand was not in the host list, so both still opened a
       pop-up containing the exact words already on screen — the hero worst of all, where the
       verse is the largest thing on the page. Abridged quotations are deliberately NOT here:
       .step-verse, .m-quote and the parentheticals inside .eg all print part of a verse or a
       range, so the pop-up still has something to add. */
    var LINKS = 'cite .ref-link, .hero-ref .ref-link';
    var HOSTS = '.verse-card, .pull, figure, .hero-verse, .grand';
    (root || document).querySelectorAll(LINKS).forEach(function (link) {
      var host = link.closest(HOSTS);
      if (!host) return;                                        /* a bare cite names nothing */
      if (!host.querySelector('[data-verse], blockquote')) return;  /* nothing printed above it */
      link.setAttribute('data-written', '');
    });
  }

  /* ---------- text cleaning ---------- */
  function escapeScriptureText(text) {
    return String(text).replace(/[&<>"']/g, function (character) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[character];
    });
  }

  /* bolls.life ships verses as small HTML fragments: footnotes and Strong's numbers go,
     <br> becomes a newline, italics survive, everything else is escaped. */
  var ITALIC_OPEN = '\u0001i\u0001';
  var ITALIC_CLOSE = '\u0001/i\u0001';
  function cleanBollsText(text) {
    var marked = String(text)
      .replace(/<s>[\s\S]*?<\/s>/gi, '')
      .replace(/<sup>[\s\S]*?<\/sup>/gi, '')
      .replace(/<br\s*\/?>/gi, '\n')
      .replace(/<\/?(?:i|em)\b[^>]*>/gi, function (m) { return m.charAt(1) === '/' ? ITALIC_CLOSE : ITALIC_OPEN; })
      .replace(/<[^>]*>/g, '');
    /* НРП marks translator-supplied words in italics; the Russian page prints them plain, as
       its baked text does. It also loses the space before a line of dialogue (сказал:— Не). */
    if (RU) marked = marked.replace(/:—/g, ': —').replace(/([.,!?;])—/g, '$1 —');
    return escapeScriptureText(marked)
      .split(ITALIC_OPEN).join(RU ? '' : '<i>')
      .split(ITALIC_CLOSE).join(RU ? '' : '</i>')
      .replace(/[ \t]*\n[ \t]*/g, '\n')
      .replace(/\n{3,}/g, '\n\n')
      .replace(/[ \t]{2,}/g, ' ')
      .trim();
  }

  function flowText(text) {
    return String(text).replace(/\s*\n+\s*/g, ' ').trim();
  }

  /* A translation's section heading arrives inside the first verse it belongs to. Headings
     lead the verse, run short, Title Case, and carry no closing punctuation; anything else
     on its own line is poetry, and poetry flows. */
  function splitHeading(text) {
    var nl = text.indexOf('\n');
    if (nl < 1) return { heading: '', body: flowText(text) };
    var head = text.slice(0, nl).trim();
    var rest = text.slice(nl + 1);
    var plain = head.replace(/<[^>]*>/g, '').trim();
    if (!plain || plain.length > 64 || /[.!?;:,—]$/.test(plain) || !rest.trim()) {
      return { heading: '', body: flowText(text) };
    }
    if (!/^[A-Z]/.test(plain)) return { heading: '', body: flowText(text) };
    var titleCase = plain.split(/\s+/).every(function (w) { return w.length < 4 || /^[^a-z]/.test(w); });
    if (!titleCase) return { heading: '', body: flowText(text) };
    return { heading: head, body: flowText(rest) };
  }

  /* ---------- translation APIs ---------- */
  var SCRIPTURE_API_BASE = 'https://esmrsky-scripture-api.esmrsky.workers.dev';
  var TPT_VERSION_ID = 1849;
  var YOUVERSION_USFM_BOOKS = {
    1: 'GEN', 2: 'EXO', 3: 'LEV', 4: 'NUM', 5: 'DEU', 6: 'JOS', 7: 'JDG', 8: 'RUT',
    9: '1SA', 10: '2SA', 11: '1KI', 12: '2KI', 13: '1CH', 14: '2CH', 15: 'EZR',
    16: 'NEH', 17: 'EST', 18: 'JOB', 19: 'PSA', 20: 'PRO', 21: 'ECC', 22: 'SNG',
    23: 'ISA', 24: 'JER', 25: 'LAM', 26: 'EZK', 27: 'DAN', 28: 'HOS', 29: 'JOL',
    30: 'AMO', 31: 'OBA', 32: 'JON', 33: 'MIC', 34: 'NAM', 35: 'HAB', 36: 'ZEP',
    37: 'HAG', 38: 'ZEC', 39: 'MAL', 40: 'MAT', 41: 'MRK', 42: 'LUK', 43: 'JHN',
    44: 'ACT', 45: 'ROM', 46: '1CO', 47: '2CO', 48: 'GAL', 49: 'EPH', 50: 'PHP',
    51: 'COL', 52: '1TH', 53: '2TH', 54: '1TI', 55: '2TI', 56: 'TIT', 57: 'PHM',
    58: 'HEB', 59: 'JAS', 60: '1PE', 61: '2PE', 62: '1JN', 63: '2JN', 64: '3JN',
    65: 'JUD', 66: 'REV'
  };
  var chapterCache = {};
  var tptPassageCache = new Map();

  function toYouVersionPassage(ref) {
    var parsed = parseReference(ref);
    if (!parsed || !YOUVERSION_USFM_BOOKS[parsed.bookId]) return '';
    var passage = YOUVERSION_USFM_BOOKS[parsed.bookId] + '.' + parsed.chapter;
    if (parsed.verseStart !== null) {
      passage += '.' + parsed.verseStart;
      if (parsed.verseEnd !== null && parsed.verseEnd !== parsed.verseStart) passage += '-' + parsed.verseEnd;
    }
    return passage;
  }

  function fetchTptPassage(passage) {
    if (!tptPassageCache.has(passage)) {
      var url = SCRIPTURE_API_BASE + '/passage?version=' + TPT_VERSION_ID + '&passage=' + encodeURIComponent(passage);
      tptPassageCache.set(passage, fetch(url, { headers: { Accept: 'application/json' } })
        .then(function (response) {
          return response.json().catch(function () { return {}; }).then(function (body) {
            if (!response.ok || !body.content) throw new Error(body.message || 'TPT could not be loaded.');
            return String(body.content).trim();
          });
        })
        .catch(function (error) {
          tptPassageCache.delete(passage);
          throw error;
        }));
    }
    return tptPassageCache.get(passage);
  }

  function fetchTptFromYouVersion(ref) {
    var passage = toYouVersionPassage(ref);
    if (!passage) return Promise.reject(new Error('Reference not recognized.'));
    return fetchTptPassage(passage).then(function (text) { return escapeScriptureText(text); });
  }

  /* The TPT source has no Pentateuch — those books read NIV instead, with a line saying so. */
  var TPT_MISSING_BOOKS = [2, 3, 4, 5];
  var TPT_FALLBACK_VERSION = 'NIV';
  /* The World English Bible stands in for NIV when the Worker can't be reached: public
     domain, modern, and labeled. bolls.life's own NIV is no longer Scripture (see
     fetchBollsChapter), so it is never the stand-in. */
  var NIV_STANDIN = 'WEB';

  /* One line beside any passage that is not the translation the reader picked. `why` is
     'missing' (TPT has no such book) or 'failed'. A WEB stand-in is marked is-standin so
     the running text can keep its built-in NIV instead of swapping in a stand-in. */
  function swapNote(asked, shown, why) {
    var lead = RU ? versionLabel(asked) + ' не удалось загрузить'
      : why === 'missing' ? asked + ' does not carry this book' : asked + ' could not be loaded';
    return '<span class="verse-fallback-note' + (shown === NIV_STANDIN ? ' is-standin' : '') + '">' + lead + tr(', so this shows ', ', поэтому показан ') + versionLabel(shown) + '.</span>';
  }

  function tptCoversBook(ref) {
    var parsed = parseReference(ref);
    return !parsed || TPT_MISSING_BOOKS.indexOf(parsed.bookId) === -1;
  }

  /* NIV comes from YouVersion through the Worker: the current NIV, under the estate's app
     key, a chapter at a time. Its HTML marks every verse (<span class="yv-v" v="23">), so
     the chapter splits into the same [{verse, text}] list bolls returns, with <br> where a
     line or paragraph breaks. bolls.life supplies the other translations, and stands in
     for NIV only when the Worker can't be reached. */
  var NIV_VERSION_ID = 111;

  function splitYouVersionChapter(html) {
    var parts = String(html)
      .replace(/<span class="yv-vlbl">[\s\S]*?<\/span>/g, '')
      .split(/<span class="yv-v" v="(\d+)[^"]*"><\/span>/);
    var verses = [];
    for (var i = 1; i < parts.length; i += 2) {
      var text = parts[i + 1]
        .replace(/<\/div>\s*<div\b[^>]*>/g, '<br>')
        .replace(/<\/?(?:div|span)\b[^>]*>/g, '')
        .replace(/&nbsp;/g, ' ').replace(/&quot;/g, '"').replace(/&#0?39;|&#x27;/g, "'").replace(/&amp;/g, '&')
        .replace(/^(?:\s*<br>)+|(?:<br>\s*)+$/g, '')
        .trim();
      if (text) verses.push({ verse: Number(parts[i]), text: text });
    }
    return verses;
  }

  function fetchYouVersionChapter(bookId, chapter) {
    var book = YOUVERSION_USFM_BOOKS[bookId];
    if (!book) return Promise.reject(new Error('Reference not recognized.'));
    var url = SCRIPTURE_API_BASE + '/passage?version=' + NIV_VERSION_ID + '&passage=' + book + '.' + chapter + '&format=html';
    return fetch(url, { headers: { Accept: 'application/json' } }).then(function (response) {
      return response.json().catch(function () { return {}; }).then(function (body) {
        if (!response.ok || !body.content) throw new Error(body.message || 'NIV could not be loaded.');
        var verses = splitYouVersionChapter(body.content);
        if (!verses.length) throw new Error('NIV chapter was empty.');
        return verses;
      });
    });
  }

  /* bolls.life sometimes answers with a notice where the text should be: since October
     2026 every NIV chapter is one "verse" saying Biblica has prohibited it. Every chapter in
     the Bible has at least two verses, so a single entry about the translation is a notice,
     and so is any response with that wording. A notice is a failure, never Scripture. */
  function isNotice(verses) {
    if (!Array.isArray(verses) || !verses.length) return false;
    var all = verses.map(function (v) { return (v && v.text) || ''; }).join(' ');
    if (/prohibited me from using|has prohibited (?:me|us|the use)/i.test(all)) return true;
    return verses.length === 1 && /\btranslation\b/i.test(all) &&
      /prohibit|copyright|licen[cs]|removed|no longer/i.test(all);
  }

  function fetchBollsChapter(version, bookId, chapter) {
    return fetch('https://bolls.life/get-text/' + version + '/' + bookId + '/' + chapter + '/').then(function (res) {
      if (!res.ok) throw new Error('API error');
      return res.json();
    }).then(function (verses) {
      if (isNotice(verses)) throw new Error('bolls.life sent a notice, not ' + version);
      return verses;
    });
  }

  function getChapter(version, bookId, chapter) {
    var cacheKey = version + '-' + bookId + '-' + chapter;
    if (!chapterCache[cacheKey]) {
      chapterCache[cacheKey] = (version === 'NIV'
        ? fetchYouVersionChapter(bookId, chapter).catch(function () {
            /* not kept under the NIV key, so the next passage tries the Worker again */
            return getChapter(NIV_STANDIN, bookId, chapter).then(function (verses) {
              delete chapterCache[cacheKey];
              var shown = verses.slice();
              shown.standIn = NIV_STANDIN;
              return shown;
            });
          })
        : fetchBollsChapter(version, bookId, chapter)
      ).catch(function (e) {
        delete chapterCache[cacheKey];
        throw e;
      });
    }
    return chapterCache[cacheKey];
  }

  /* `asked`/`why` are set when this read is already a stand-in (TPT reading NIV). */
  function fetchFromBolls(ref, version, asked, why) {
    var parsed = parseReference(ref);
    if (!parsed) return Promise.resolve(tr('Reference not recognized.', 'Ссылка не распознана.'));
    return getChapter(version, parsed.bookId, parsed.chapter).then(function (verses) {
      if (!verses || !verses.length) return tr('Verse not found.', 'Стих не найден.');
      var filtered;
      if (parsed.verseStart !== null) {
        if (parsed.verseEnd !== null) {
          filtered = verses.filter(function (v) { return v.verse >= parsed.verseStart && v.verse <= parsed.verseEnd; });
        } else {
          filtered = verses.filter(function (v) { return v.verse === parsed.verseStart; });
        }
      } else {
        filtered = verses.slice(0, 3);
      }
      if (!filtered.length) return tr('Verse not found in ' + version + '.', 'Стих не найден в ' + versionLabel(version) + '.');
      var shown = verses.standIn || version;
      var note = asked ? swapNote(asked, shown, why) : shown !== version ? swapNote(version, shown, 'failed') : '';
      return filtered.map(function (v) { return cleanBollsText(v.text); }).join(' ') + (note ? '\n' + note : '');
    }, function () {
      return tr('Could not retrieve scripture text.', 'Не удалось загрузить текст Писания.');
    });
  }

  function loadVerseText(ref, version) {
    if (version !== 'TPT') return fetchFromBolls(ref, version);
    if (tptCoversBook(ref)) {
      return fetchTptFromYouVersion(ref).catch(function () {
        return fetchFromBolls(ref, TPT_FALLBACK_VERSION, 'TPT', 'failed');
      });
    }
    return fetchFromBolls(ref, TPT_FALLBACK_VERSION, 'TPT', 'missing');
  }

  /* ---------- passage context (the lightbox body) ---------- */
  var CONTEXT_RADIUS = 9;

  function loadBollsContext(parsed, version, radius, asked, why) {
    return getChapter(version, parsed.bookId, parsed.chapter).then(function (verses) {
      if (!verses || !verses.length) throw new Error('Verse not found.');
      var shown = verses.standIn || version;
      var swap = asked ? swapNote(asked, shown, why) : shown !== version ? swapNote(version, shown, 'failed') : '';
      var selectedStart = parsed.verseStart === null ? 1 : parsed.verseStart;
      var selectedEnd = parsed.verseEnd || selectedStart;
      var rangeStart = selectedStart - radius;
      var rangeEnd = selectedEnd + radius;
      var rows = verses
        .filter(function (v) { return v.verse >= rangeStart && v.verse <= rangeEnd; })
        .map(function (v) { return { chapter: parsed.chapter, verse: v.verse, text: v.text }; });

      var pre = Promise.resolve();
      /* A passage does not stop where the chapter file does. */
      if (rangeStart < 1 && parsed.chapter > 1) {
        pre = getChapter(version, parsed.bookId, parsed.chapter - 1).catch(function () { return null; })
          .then(function (prev) {
            if (prev && prev.length) {
              var wanted = 1 - rangeStart;
              var tail = prev.slice(Math.max(0, prev.length - wanted));
              rows.unshift.apply(rows, tail.map(function (v) { return { chapter: parsed.chapter - 1, verse: v.verse, text: v.text }; }));
            }
          });
      }
      var post = Promise.resolve();
      if (rangeEnd > verses.length) {
        post = getChapter(version, parsed.bookId, parsed.chapter + 1).catch(function () { return null; })
          .then(function (next) {
            if (next && next.length) {
              var headRows = next.slice(0, rangeEnd - verses.length);
              rows.push.apply(rows, headRows.map(function (v) { return { chapter: parsed.chapter + 1, verse: v.verse, text: v.text }; }));
            }
          });
      }
      return Promise.all([pre, post]).then(function () {
        return '<p class="context-passage">' + rows.map(function (v) {
          var selected = v.chapter === parsed.chapter && v.verse >= selectedStart && v.verse <= selectedEnd;
          var parts = splitHeading(cleanBollsText(v.text));
          var num = v.chapter === parsed.chapter ? String(v.verse) : v.chapter + ':' + v.verse;
          return (parts.heading ? '<b class="context-heading">' + parts.heading + '</b>' : '') +
            '<span class="context-verse' + (selected ? ' is-selected' : '') + '"><sup class="context-verse-number">' + num +
            '</sup><span class="ctx-t">' + parts.body + '</span></span>';
        }).join(' ') + '</p>' + (swap ? '<p class="context-fallback-note">' + swap + '</p>' : '');
      });
    });
  }

  function loadTptContext(parsed, radius) {
    var book = YOUVERSION_USFM_BOOKS[parsed.bookId];
    if (!book) return Promise.reject(new Error('Reference not recognized.'));
    var selectedStart = parsed.verseStart === null ? 1 : parsed.verseStart;
    var selectedEnd = parsed.verseEnd || selectedStart;
    var beforeStart = Math.max(1, selectedStart - radius);
    var afterEnd = selectedEnd + radius;
    var passage = function (start, end) { return book + '.' + parsed.chapter + '.' + start + (end > start ? '-' + end : ''); };
    var requests = [];

    if (beforeStart < selectedStart) {
      requests.push(fetchTptPassage(passage(beforeStart, selectedStart - 1)).then(function (text) {
        return '<span class="context-block">' + flowText(escapeScriptureText(text)) + '</span>';
      }));
    }
    requests.push(fetchTptPassage(passage(selectedStart, selectedEnd)).then(function (text) {
      return '<span class="context-block is-selected">' + flowText(escapeScriptureText(text)) + '</span>';
    }));
    requests.push(fetchTptPassage(passage(selectedEnd + 1, afterEnd)).then(function (text) {
      return '<span class="context-block">' + flowText(escapeScriptureText(text)) + '</span>';
    }));

    return Promise.allSettled(requests).then(function (results) {
      var blocks = results.filter(function (r) { return r.status === 'fulfilled'; }).map(function (r) { return r.value; });
      if (!blocks.length) throw new Error('Verse not found.');
      return '<p class="context-passage">' + blocks.join(' ') + '</p>';
    });
  }

  function loadVerseContext(ref, version, radius) {
    var parsed = parseReference(ref);
    if (!parsed) return Promise.reject(new Error('Reference not recognized.'));
    if (version !== 'TPT') return loadBollsContext(parsed, version, radius);
    if (TPT_MISSING_BOOKS.indexOf(parsed.bookId) === -1) {
      return loadTptContext(parsed, radius).catch(function () {
        return loadBollsContext(parsed, TPT_FALLBACK_VERSION, radius, 'TPT', 'failed');
      });
    }
    return loadBollsContext(parsed, TPT_FALLBACK_VERSION, radius, 'TPT', 'missing');
  }

  /* ---------- tooltip + dialog ---------- */
  var tooltipEl = null;
  var tooltipTimer = null;
  var tooltipPinned = false;

  /* ----------------------------------------------------- background scroll */
  /* A pop-up that lets the page slide about underneath it reads as a fault. So
     while the context dialog is open, or a verse pop-up is pinned, the document
     is held still and the scrolling happens inside the viewer. `position: fixed`
     on the body, rather than `overflow: hidden`, is what iOS honours; offsetting
     it by the frozen scroll keeps the view — and the pop-up, which is positioned
     in document coordinates — exactly where they were. The depth counter matters
     because "see in context" locks the dialog while the pop-up that opened it is
     still unlocking on its timer. */
  var lockDepth = 0;
  var lockTop = 0;
  var lockLeft = 0;
  var lockPrev = null;
  var tipLocked = false;
  var ctxLocked = false;

  function docScrollY() { return lockDepth ? lockTop : (window.scrollY || window.pageYOffset || 0); }
  function docScrollX() { return lockDepth ? lockLeft : (window.scrollX || window.pageXOffset || 0); }

  function lockScroll() {
    if (lockDepth++) return;
    var doc = document.documentElement;
    var body = document.body;
    lockTop = window.scrollY || window.pageYOffset || 0;
    lockLeft = window.scrollX || window.pageXOffset || 0;
    var gutter = window.innerWidth - doc.clientWidth;
    lockPrev = {
      position: body.style.position, top: body.style.top, left: body.style.left,
      right: body.style.right, paddingRight: body.style.paddingRight
    };
    body.style.position = 'fixed';
    body.style.top = -lockTop + 'px';
    body.style.left = -lockLeft + 'px';
    body.style.right = '0';
    if (gutter > 0) body.style.paddingRight = gutter + 'px';
    doc.classList.add('esv-scroll-locked');
  }

  function unlockScroll() {
    if (!lockDepth || --lockDepth) return;
    var body = document.body;
    if (lockPrev) {
      body.style.position = lockPrev.position;
      body.style.top = lockPrev.top;
      body.style.left = lockPrev.left;
      body.style.right = lockPrev.right;
      body.style.paddingRight = lockPrev.paddingRight;
      lockPrev = null;
    }
    document.documentElement.classList.remove('esv-scroll-locked');
    try { window.scrollTo({ top: lockTop, left: lockLeft, behavior: 'instant' }); }
    catch (e) { window.scrollTo(lockLeft, lockTop); }
  }

  function setTipLock(on) { if (on !== tipLocked) { tipLocked = on; if (on) lockScroll(); else unlockScroll(); } }
  function setCtxLock(on) { if (on !== ctxLocked) { ctxLocked = on; if (on) lockScroll(); else unlockScroll(); } }

  function ensureScrollBehaviourCss() {
    if (document.getElementById('esv-behaviour')) return;
    var style = document.createElement('style');
    style.id = 'esv-behaviour';
    style.textContent =
      'html.esv-scroll-locked{overflow:hidden!important}' +
      '.verse-tooltip{max-height:min(70dvh,620px);overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}' +
      '.tooltip-actions,.verse-tooltip-actions{position:sticky;bottom:0;background:inherit}' +
      '.verse-context-dialog,.context-dialog-body,.verpick-menu{overscroll-behavior:contain}' +
      '.context-dialog-body{-webkit-overflow-scrolling:touch}';
    (document.head || document.documentElement).appendChild(style);
  }
  var tooltipRequestId = 0;
  var tooltipLink = null;
  var tooltipRef = '';
  var contextDialogEl = null;
  var contextRequestId = 0;
  var contextVersionPicker = null;

  /* ---------- the passage dialog is a reader ----------
     Once a whole chapter is open in it, it is no longer a pop-up — it is somewhere you read for
     a few minutes, and it wants the same dials The Thread's dialog has. All three are scoped to
     the dialog by attributes on it, which is the cheap mechanism: `--ctx-fs` and the two
     attributes are inherited, so the stylesheet can transition `font-size` and `line-height` on
     the one block that moves. Nothing here goes near a document-wide view transition — on The
     Thread that is exactly what made the panel close under a second press. */
  /* Fixed faces, not the page's. See the --read-* tokens in styles.css. */
  var CTX_FACES = [
    ['text', 'Literata', tr('serif, built for screen reading', 'антиква для чтения с экрана')],
    ['display', 'Source Serif', tr('serif, more contrast', 'антиква, контрастнее')],
    ['sans', 'Atkinson', tr('sans, drawn for low vision', 'гротеск для слабого зрения')]
  ];
  var CTX_LH = ['snug', 'normal', 'roomy'];
  var CTX_LH_LABEL = { snug: tr('snug', 'плотно'), normal: tr('normal', 'обычно'), roomy: tr('roomy', 'свободно') };
  var CTX_FS_STEPS = [0.88, 0.94, 1, 1.08, 1.18, 1.3];
  var ctxType = 'text', ctxLh = 'normal', ctxFsIndex = 2;
  /* Off by default: a verse number every twenty words and a publisher's section heading
     every few verses are apparatus, and the passage reads better as the prose it is. Both
     are one press away, and the CSS hides them on the attribute being ABSENT rather than on
     it being "off", so nothing flashes on screen before this is read back. */
  var ctxNums = false, ctxHeads = false;

  function readingPanelHtml() {
    return '<span class="ctxp-head">' + tr('Typeface', 'Шрифт') + ' <b class="ctxp-head-val">Literata</b></span>' +
      '<div class="ctxp-faces" data-ctxp="type">' +
      CTX_FACES.map(function (f) {
        return '<button type="button" data-v="' + f[0] + '" data-name="' + f[1] + '" aria-pressed="false"' +
          ' title="' + f[1] + ' \u2014 ' + f[2] + '" aria-label="' + f[1] + ', ' + f[2] + '">' +
          '<b>A</b><i>a</i></button>';
      }).join('') + '</div>' +
      '<span class="ctxp-head">' + tr('Line height', 'Интервал') + '</span>' +
      '<div class="ctxp-seg" data-ctxp="lh">' +
      CTX_LH.map(function (v) {
        return '<button type="button" data-v="' + v + '" aria-pressed="false">' + CTX_LH_LABEL[v] + '</button>';
      }).join('') + '</div>' +
      '<span class="ctxp-head">' + tr('Text size', 'Размер текста') + '</span>' +
      /* Two equal halves in a pill read as a two-way preset, not as a ladder you can walk.
         A minus, the value you are on, and a plus say what it actually is. */
      '<div class="ctxp-step" data-ctxp="fs">' +
      '<button type="button" data-step="-1" aria-label="' + tr('Smaller passage text', 'Меньше текст') + '"><span class="sz-op" aria-hidden="true">\u2212</span></button>' +
      '<span class="ctxp-val">100%</span>' +
      '<button type="button" data-step="1" aria-label="' + tr('Larger passage text', 'Больше текст') + '"><span class="sz-op" aria-hidden="true">+</span></button>' +
      '</div>' +
      contextShowsHtml() +
      '<div class="ctxp-foot"><button class="ctxp-reset" type="button" data-ctxp-reset>' + tr('Reset', 'Сбросить') + '</button></div>';
  }

  /* One element, moved rather than duplicated — beside "Even more context" on a desktop
     footer that has room for it, and inside the settings panel on a phone where the footer
     is already two controls wide. `data-show` rather than the panel's `data-ctxp`/`data-v`
     on purpose: these are two independent switches, not one choice out of a set, and the
     shape keeps them out of the panel's single-select handler while sitting inside it. */
  function contextShowsHtml() {
    return '<div class="ctx-shows"><span class="ctxp-head">' + tr('Show in the passage', 'Показывать в отрывке') + '</span>' +
      '<button type="button" data-show="nums" aria-pressed="false">' + tr('Verse numbers', 'Номера стихов') + '</button>' +
      '<button type="button" data-show="heads" aria-pressed="false">' + tr('Headings', 'Заголовки') + '</button>' +
      '</div>';
  }

  function setContextShow(which, on) {
    if (which === 'nums') ctxNums = !!on; else ctxHeads = !!on;
    lsSet('faith-ctx-' + which, on ? 'on' : 'off');
    if (contextDialogEl) contextDialogEl.dataset[which] = on ? 'on' : 'off';
    document.querySelectorAll('.ctx-shows button[data-show="' + which + '"]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(!!on));
    });
  }

  function markCtxButtons(group, value) {
    var wrap = contextDialogEl && contextDialogEl.querySelector('[data-ctxp="' + group + '"]');
    if (!wrap) return;
    wrap.querySelectorAll('button[data-v]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.v === value));
    });
  }

  function applyCtxType(v) {
    ctxType = CTX_FACES.some(function (f) { return f[0] === v; }) ? v : 'text';
    lsSet('faith-ctx-type', ctxType);
    markCtxButtons('type', ctxType);
    if (!contextDialogEl) return;
    contextDialogEl.dataset.ctxType = ctxType;
    var name = contextDialogEl.querySelector('.ctxp-head-val');
    var chosen = contextDialogEl.querySelector('.ctxp-faces button[data-v="' + ctxType + '"]');
    if (name && chosen) name.textContent = chosen.dataset.name;
  }

  function applyCtxLh(v) {
    ctxLh = CTX_LH.indexOf(v) >= 0 ? v : 'normal';
    lsSet('faith-ctx-lh', ctxLh);
    markCtxButtons('lh', ctxLh);
    if (contextDialogEl) contextDialogEl.dataset.ctxLh = ctxLh;
  }

  function applyCtxFs(i) {
    ctxFsIndex = Math.max(0, Math.min(CTX_FS_STEPS.length - 1, isNaN(i) ? 2 : i));
    lsSet('faith-ctx-fs', String(ctxFsIndex));
    if (!contextDialogEl) return;
    contextDialogEl.style.setProperty('--ctx-fs', String(CTX_FS_STEPS[ctxFsIndex]));
    var val = contextDialogEl.querySelector('.ctxp-val');
    if (val) val.textContent = Math.round(CTX_FS_STEPS[ctxFsIndex] * 100) + '%';
    contextDialogEl.querySelectorAll('[data-ctxp="fs"] button[data-step]').forEach(function (b) {
      var dir = +b.dataset.step;
      b.disabled = (dir < 0 && ctxFsIndex === 0) || (dir > 0 && ctxFsIndex === CTX_FS_STEPS.length - 1);
    });
  }

  function wireReadingPanel() {
    var wrap = contextDialogEl.querySelector('.ctxprefs');
    var btn = wrap.querySelector('.ctxprefs-btn');
    var menu = wrap.querySelector('.ctxprefs-menu');
    var close = function () { menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); wrap.classList.remove('open'); };
    var open = function () { menu.hidden = false; btn.setAttribute('aria-expanded', 'true'); wrap.classList.add('open'); };

    btn.addEventListener('click', function (ev) { ev.stopPropagation(); menu.hidden ? open() : close(); });
    menu.addEventListener('click', function (ev) {
      ev.stopPropagation();
      if (ev.target.closest('[data-ctxp-reset]')) {
        applyCtxType('text'); applyCtxLh('normal'); applyCtxFs(2);
        setContextShow('nums', false); setContextShow('heads', false);
        return;
      }
      var step = ev.target.closest('[data-ctxp="fs"] button[data-step]');
      if (step) { applyCtxFs(ctxFsIndex + (+step.dataset.step)); return; }
      var b = ev.target.closest('[data-ctxp] button[data-v]');
      if (!b) return;
      if (b.closest('[data-ctxp]').dataset.ctxp === 'type') applyCtxType(b.dataset.v);
      else applyCtxLh(b.dataset.v);
    });
    /* The dialog is modal, so a click anywhere else in it is "outside" this panel. */
    contextDialogEl.addEventListener('click', function (ev) {
      if (!menu.hidden && !wrap.contains(ev.target)) close();
    });
    contextDialogEl.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && !menu.hidden) { ev.stopPropagation(); ev.preventDefault(); close(); btn.focus(); }
    });

    var savedFs = parseInt(lsGet('faith-ctx-fs'), 10);
    applyCtxType(lsGet('faith-ctx-type') || 'text');
    applyCtxLh(lsGet('faith-ctx-lh') || 'normal');
    applyCtxFs(isNaN(savedFs) ? 2 : savedFs);
    setContextShow('nums', lsGet('faith-ctx-nums') === 'on');
    setContextShow('heads', lsGet('faith-ctx-heads') === 'on');

    /* Two independent switches, so their own handler — the panel's runs on
       [data-ctxp] and would treat these as one choice out of a set. Delegated from
       the dialog because the group moves between the footer and the panel. */
    contextDialogEl.addEventListener('click', function (ev) {
      var t = ev.target.closest('.ctx-shows button[data-show]');
      if (!t) return;
      ev.stopPropagation();
      setContextShow(t.dataset.show, t.getAttribute('aria-pressed') !== 'true');
    });

    /* The controls that change HOW the passage reads belong beside the one that changes
       how much of it there is — until the footer runs out of room. */
    var footMQ = window.matchMedia('(max-width: 720px)');
    var foot = contextDialogEl.querySelector('.context-dialog-foot');
    var shows = contextDialogEl.querySelector('.ctx-shows');
    var place = function () {
      if (footMQ.matches) menu.insertBefore(shows, menu.querySelector('.ctxp-foot'));
      else foot.insertBefore(shows, foot.firstChild);
    };
    place();
    if (footMQ.addEventListener) footMQ.addEventListener('change', function () { close(); place(); });
    else if (footMQ.addListener) footMQ.addListener(place);
  }

  var GEAR_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 8h9M17.5 8H20M4 16h3.5M12 16h8"/><circle cx="15.2" cy="8" r="2.3"/><circle cx="9.7" cy="16" r="2.3"/></svg>';

  var BOOK_SVG = '<svg class="verpick-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 6.2C10 4.4 7 4.1 4 4.6V19c3-.5 6-.2 8 1.6 2-1.8 5-2.1 8-1.6V4.6c-3-.5-6-.2-8 1.6z"/><path d="M12 6.2v14.4"/></svg>';
  var CARET_SVG = '<svg class="verpick-caret" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6.5 9.8 5.5 5 5.5-5"/></svg>';

  function initTooltip() {
    tooltipEl = document.createElement('div');
    tooltipEl.className = 'verse-tooltip';
    document.body.appendChild(tooltipEl);

    contextDialogEl = document.createElement('dialog');
    contextDialogEl.className = 'verse-context-dialog';
    contextDialogEl.tabIndex = -1;
    contextDialogEl.innerHTML =
      '<div class="context-dialog-inner">' +
      '  <header class="context-dialog-head"><div><span class="label smallcaps">' + tr('See in context', 'В контексте') + '</span><h3></h3></div>' +
      '  <div class="context-dialog-actions"><div class="verpick context-verpick">' +
      '    <button class="verpick-btn" type="button" aria-haspopup="listbox" aria-expanded="false" title="' + tr('Bible translation', 'Перевод Библии') + '">' +
      BOOK_SVG +
      '      <span class="verpick-val">' + versionLabel(ACTIVE_VERSION) + '</span>' +
      CARET_SVG +
      '    </button><div class="verpick-menu" role="listbox" aria-label="' + tr('Bible translation', 'Перевод Библии') + '" hidden></div></div>' +
      '    <div class="ctxprefs">' +
      '      <button class="ctxprefs-btn" type="button" aria-haspopup="dialog" aria-expanded="false" aria-label="' + tr('Reading settings', 'Настройки чтения') + '" title="' + tr('Reading settings', 'Настройки чтения') + '">' + GEAR_SVG + '</button>' +
      '      <div class="ctxprefs-menu" role="dialog" aria-label="' + tr('Reading settings', 'Настройки чтения') + '" hidden>' + readingPanelHtml() + '</div>' +
      '    </div>' +
      '    <button class="context-dialog-close" type="button" aria-label="' + tr('Close', 'Закрыть') + '">' +
      '      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6.6 6.6l10.8 10.8M17.4 6.6 6.6 17.4"/></svg>' +
      '    </button></div></header>' +
      '  <div class="context-dialog-body" aria-live="polite"></div>' +
      '  <footer class="context-dialog-foot"><button class="context-more-button" type="button">' + tr('Even more context', 'Ещё шире контекст') + '</button></footer>' +
      '</div>';
    document.body.appendChild(contextDialogEl);
    var contextPickerWrap = contextDialogEl.querySelector('.context-verpick');
    contextPickerWrap.querySelector('.verpick-menu').innerHTML = versionMenuHtml(tr('Read in', 'Читать в переводе'));
    wireReadingPanel();
    contextVersionPicker = wireVersionPicker(contextPickerWrap, function (code) {
      contextDialogEl.dataset.version = code;
      refreshVerseContext(true);
      refreshLiveVerses();
    });

    /* Click, never hover (November 5, 2026, with the estate's shared reader): a pop-up that
       appears because the pointer crossed a word covers the line being read. Every device now
       works the way a phone always did: click a reference for its pop-up, "See in context" for
       the passage, and a second click, a click elsewhere or Escape to close. */
    document.body.addEventListener('click', function (ev) {
      var link = ev.target.closest('.ref-link');
      if (link) {
        ev.preventDefault();
        var ref = link.dataset.ref || link.textContent;
        if (!ref) return;
        /* On touch the first tap normally pins the little pop-up, because there was no hover
           to show the verse. Under a verse that is already printed there is nothing for that
           tap to reveal, so it goes straight to the passage — the same place the pointer
           click goes, and the only thing the reader could still be asking for. */
        if (link.hasAttribute('data-written')) {
          contextTrigger = link;
          openVerseContext(ref, getVersion());
          hideTooltip(true, true);
        } else if (tooltipPinned && tooltipLink === link) {
          hideTooltip(true);
        } else {
          showTooltip(link, ref, true);
        }
        return;
      }
      var contextButton = ev.target.closest('.tooltip-context-button');
      if (contextButton) {
        contextTrigger = tooltipLink;
        openVerseContext(contextButton.dataset.ref, contextButton.dataset.version);
        hideTooltip(true, true);
        return;
      }
      if (tooltipPinned && !ev.target.closest('.verse-tooltip') && !ev.target.closest('.verpick')) hideTooltip(true, true);
    });

    document.addEventListener('keydown', function (ev) {
      if (ev.key !== 'Escape' || !tooltipPinned) return;
      if (contextDialogEl && contextDialogEl.open) return;
      if (document.querySelector('.verpick.open')) return;
      ev.preventDefault();
      hideTooltip(true);
    });

    contextDialogEl.querySelector('.context-dialog-close').addEventListener('click', closeVerseContext);
    /* Escape arrives as `cancel`; take it so the close eases like the button's. An open
       picker or settings panel inside the dialog takes Escape first. */
    contextDialogEl.addEventListener('cancel', function (ev) {
      ev.preventDefault();
      if (contextDialogEl.querySelector('.verpick.open') || contextDialogEl.querySelector('.ctxprefs-menu:not([hidden])')) return;
      closeVerseContext();
    });
    contextDialogEl.querySelector('.context-more-button').addEventListener('click', function () {
      contextDialogEl.dataset.radius = String((parseInt(contextDialogEl.dataset.radius, 10) || CONTEXT_RADIUS) + 8);
      refreshVerseContext(true);
    });
    contextDialogEl.addEventListener('close', function () {
      setCtxLock(false);
      if (contextVersionPicker) contextVersionPicker.close();
      var back = contextTrigger;
      contextTrigger = null;
      if (back && back.isConnected) { try { back.focus({ preventScroll: true }); } catch (e) { /* fine */ } }
    });
    contextDialogEl.addEventListener('click', function (ev) {
      if (ev.target === contextDialogEl) closeVerseContext();
    });
  }

  function refreshPinnedTooltip() {
    if (!tooltipPinned || !tooltipLink || !tooltipRef) return;
    if (!tooltipLink.isConnected) return;
    fillTooltip(tooltipRef, getVersion(), ++tooltipRequestId);
  }

  function positionTooltip(link) {
    var rect = link.getBoundingClientRect();
    var scrollY = docScrollY();
    var scrollX = docScrollX();
    var width = Math.min(350, window.innerWidth - 28);
    var roomBelow = window.innerHeight - rect.bottom;
    var below = roomBelow > 190 || roomBelow > rect.top;
    if (below) {
      tooltipEl.style.top = (scrollY + rect.bottom + 8) + 'px';
      tooltipEl.style.transform = 'none';
    } else {
      tooltipEl.style.top = (scrollY + rect.top - 8) + 'px';
      tooltipEl.style.transform = 'translateY(-100%)';
    }
    tooltipEl.style.left = Math.max(scrollX + 14, Math.min(scrollX + rect.left, scrollX + window.innerWidth - width - 14)) + 'px';
    /* A pinned pop-up freezes the page, so anything of it hanging below the fold
       would be unreachable — its own buttons included. Give it the room it has
       and let the verse scroll inside it. */
    var room = (below ? roomBelow : rect.top) - 22;
    tooltipEl.style.maxHeight = Math.max(168, Math.min(620, Math.round(window.innerHeight * 0.7), room)) + 'px';
  }

  function fillTooltip(ref, version, requestId) {
    var box = tooltipEl.querySelector('.tooltip-text');
    if (box) box.classList.add('is-loading');
    var label = tooltipEl.querySelector('.tooltip-ref');
    if (label) label.textContent = ref + ' (' + versionLabel(version) + ')';
    var button = tooltipEl.querySelector('.tooltip-context-button');
    if (button) { button.dataset.ref = ref; button.dataset.version = version; }
    return loadVerseText(ref, version).then(function (text) {
      if (requestId !== tooltipRequestId) return;
      var b = tooltipEl.querySelector('.tooltip-text');
      if (b) { b.classList.remove('is-loading'); b.innerHTML = text; }
    }).catch(function () {
      if (requestId !== tooltipRequestId) return;
      var b = tooltipEl.querySelector('.tooltip-text');
      if (b) { b.classList.remove('is-loading'); b.innerHTML = '<span style="color:var(--c-fear)">' + tr('Unable to load verse.', 'Не удалось загрузить стих.') + '</span>'; }
    });
  }

  function tooltipActionHtml(ref, version) {
    return '<div class="tooltip-actions"><button class="tooltip-context-button" type="button" data-ref="' +
      escapeScriptureText(ref) + '" data-version="' + version + '">' + tr('See in context', 'Показать контекст') + '</button></div>';
  }

  function showTooltip(link, ref, pinned) {
    if (tooltipTimer) clearTimeout(tooltipTimer);
    tooltipPinned = Boolean(pinned);
    tooltipLink = link;
    tooltipRef = ref;
    var requestId = ++tooltipRequestId;
    var version = getVersion();
    positionTooltip(link);
    tooltipEl.innerHTML =
      '<span class="tooltip-ref">' + escapeScriptureText(ref) + ' (' + versionLabel(version) + ')</span>' +
      '<div class="tooltip-text is-loading">' + tr('Reading…', 'Читаю…') + '</div>' +
      tooltipActionHtml(ref, version);
    tooltipEl.classList.toggle('is-pinned', tooltipPinned);
    tooltipEl.classList.add('open');
    /* Positioned first, frozen second: locking zeroes the window's scroll, and a
       pop-up measured after that would land at the top of the page. */
    setTipLock(tooltipPinned);
    tooltipEl.scrollTop = 0;
    fillTooltip(ref, version, requestId);
  }

  /* `keepFocus` for closes caused elsewhere; Escape and a second click hand focus back to the
     reference so a keyboard reader never lands at the top of the document. */
  function hideTooltip(force, keepFocus) {
    if (tooltipPinned && !force) return;
    if (tooltipTimer) clearTimeout(tooltipTimer);
    if (!keepFocus && tooltipLink && tooltipLink.isConnected && tooltipEl.contains(document.activeElement)) {
      try { tooltipLink.focus({ preventScroll: true }); } catch (e) { /* fine */ }
    }
    tooltipTimer = setTimeout(function () {
      tooltipPinned = false;
      setTipLock(false);
      tooltipEl.classList.remove('open');
      tooltipEl.classList.remove('is-pinned');
    }, 200);
  }

  function refreshVerseContext(preserveSelection) {
    if (!contextDialogEl) return;
    var ref = contextDialogEl.dataset.ref;
    var version = contextDialogEl.dataset.version || getVersion();
    var radius = parseInt(contextDialogEl.dataset.radius, 10) || CONTEXT_RADIUS;
    if (!ref) return;
    var requestId = ++contextRequestId;
    var body = contextDialogEl.querySelector('.context-dialog-body');
    var moreButton = contextDialogEl.querySelector('.context-more-button');
    var selectedBefore = preserveSelection && body.querySelector('.is-selected');
    var selectedOffsetBefore = selectedBefore ? selectedBefore.offsetTop : 0;
    var scrollBefore = body.scrollTop;
    if (!preserveSelection) body.innerHTML = '<p class="context-loading">' + tr('Loading surrounding verses…', 'Загружаю соседние стихи…') + '</p>';
    else { body.style.minHeight = body.offsetHeight + 'px'; body.classList.add('is-refreshing'); }
    moreButton.disabled = true;
    moreButton.textContent = preserveSelection ? tr('Loading more…', 'Загружаю ещё…') : tr('Even more context', 'Ещё шире контекст');

    loadVerseContext(ref, version, radius).then(function (html) {
      if (requestId !== contextRequestId) return;
      body.classList.remove('is-refreshing');
      body.innerHTML = html;
      requestAnimationFrame(function () { body.style.minHeight = ''; });
      if (preserveSelection) {
        var selectedAfter = body.querySelector('.is-selected');
        if (selectedAfter) body.scrollTop = scrollBefore + selectedAfter.offsetTop - selectedOffsetBefore;
      }
      moreButton.disabled = false;
      moreButton.textContent = tr('Even more context', 'Ещё шире контекст');
    }).catch(function () {
      if (requestId !== contextRequestId) return;
      body.classList.remove('is-refreshing');
      body.style.minHeight = '';
      body.innerHTML = '<p>' + tr('Unable to load the surrounding verses right now.', 'Сейчас не удалось загрузить соседние стихи.') + '</p>';
      moreButton.disabled = false;
      moreButton.textContent = tr('Even more context', 'Ещё шире контекст');
    });
  }

  /* The dialog fades out before it closes (dialog and backdrop, WAAPI, so no stylesheet rule
     can clobber it); reduced motion closes at once. */
  var contextTrigger = null;
  var contextClosing = false;
  function closeVerseContext() {
    var d = contextDialogEl;
    if (!d || !d.open || contextClosing) return;
    var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce || typeof d.animate !== 'function') { d.close(); return; }
    contextClosing = true;
    var opts = { duration: 200, easing: 'cubic-bezier(.4,0,.2,1)', fill: 'forwards' };
    var anims = [d.animate([{ opacity: getComputedStyle(d).opacity }, { opacity: 0 }], opts)];
    try { anims.push(d.animate([{ opacity: 1 }, { opacity: 0 }], Object.assign({ pseudoElement: '::backdrop' }, opts))); }
    catch (e) { /* the backdrop goes with the close */ }
    var done = false;
    var finish = function () {
      if (done) return;
      done = true;
      contextClosing = false;
      d.close();
      anims.forEach(function (a) { try { a.cancel(); } catch (e) { /* fine */ } });
    };
    anims[0].finished.then(finish, finish);
    setTimeout(finish, 320);
  }

  function openVerseContext(ref, version) {
    if (!contextDialogEl || !ref) return;
    if (!contextTrigger && document.activeElement && document.activeElement !== document.body) contextTrigger = document.activeElement;
    version = version || getVersion();
    contextDialogEl.dataset.ref = ref;
    contextDialogEl.dataset.version = version;
    contextDialogEl.dataset.radius = String(CONTEXT_RADIUS);
    contextDialogEl.querySelector('h3').textContent = formatReferenceTitle(ref);
    applyVersion(version);
    var body = contextDialogEl.querySelector('.context-dialog-body');
    body.scrollTop = 0;
    if (!contextDialogEl.open) {
      if (typeof contextDialogEl.showModal === 'function') contextDialogEl.showModal();
      else contextDialogEl.setAttribute('open', '');
    }
    setCtxLock(true);
    contextDialogEl.focus({ preventScroll: true });
    refreshVerseContext(false);
  }

  /* ---------- live verses: [data-verse] blocks follow the picker ---------- */
  var liveVerseEls = [];

  /* A whole verse brings its own speech marks, and the slot wraps it in another pair.
     When speech opens the verse, the outer pair stands in for it. When a narrator
     leads in ("He said, “Why…?”"), the speech nests as single quotes, and a quote
     that runs on into the next verse is closed here. A verse that ends mid-sentence
     ends on a full stop. */
  function nestQuotes(text) {
    var o = (text.match(/“/g) || []).length;
    var c = (text.match(/”/g) || []).length;
    var startQ = /^“/.test(text), endQ = /”$/.test(text);
    if (startQ && (endQ ? o === c : o === c + 1)) {
      /* YouVersion sets a space between stacked marks (“ ‘If you can’?”) */
      text = text.replace(/^“\s*/, '').replace(/”$/, '');
    } else {
      /* a close with no open belongs to speech begun in an earlier verse */
      if (endQ && c > o) { text = text.slice(0, -1); c--; }
      var runsOn = o > c;
      text = text.replace(/“/g, '‘').replace(/”/g, '’');
      if (runsOn) text += '’';
    }
    return text.replace(/[,;:](’?)$/, '.$1');
  }

  /* The same rule in Russian marks: the slot wraps a verse in «», so speech inside it nests as
     „“, and a verse that opens on a dialogue dash drops it (the guillemets stand in). The baked
     НРП on /faith/ru/ was written by this rule, so switching back from СП reproduces it exactly. */
  function nestQuotesRu(text) {
    var o = (text.match(/«/g) || []).length;
    var c = (text.match(/»/g) || []).length;
    var startQ = /^«/.test(text), endQ = /»$/.test(text);
    if (startQ && (endQ ? o === c : o === c + 1)) {
      text = text.replace(/^«\s*/, '').replace(/»$/, '');
    } else {
      if (endQ && c > o) { text = text.slice(0, -1); c--; }
      var runsOn = o > c;
      text = text.replace(/«/g, '„').replace(/»/g, '“');
      if (runsOn) text += '“';
    }
    text = text.replace(/^[—–]\s*/, '');
    return text.replace(/[,;:](“?)$/, '.$1');
  }

  function swapVerse(el, version) {
    var ref = el.dataset.verse && slotRef(el.dataset.verse);
    if (!ref) return;
    el.classList.add('is-swapping');
    var token = version + '|' + ref;
    el.dataset.pending = token;
    loadVerseText(ref, version).then(function (text) {
      if (el.dataset.pending !== token) return;
      /* Errors keep the built-in fallback text rather than replacing scripture with an apology. */
      if (/^(Could not retrieve|Verse not found|Reference not recognized|Не удалось загрузить|Стих не найден|Ссылка не распознана)/.test(text)) {
        el.classList.remove('is-swapping');
        return;
      }
      /* The markup already holds NIV, so a WEB stand-in for NIV would only make the page
         worse: keep the built-in text, the same as an error. */
      if (version === 'NIV' && /is-standin/.test(text)) {
        el.classList.remove('is-swapping');
        return;
      }
      /* A translation's section heading rides inside the first verse ("By Faith<br/>Now
         faith is…") — folded into a flowing quote it reads as stray words. Strip it. */
      var noteMatch = text.match(/<span class="verse-fallback-note[^"]*">[\s\S]*?<\/span>/);
      var parts = splitHeading(noteMatch ? text.replace(noteMatch[0], '') : text);
      var flowed = flowText(parts.body);
      var note = noteMatch ? noteMatch[0] : '';
      el.innerHTML = RU ? '«' + nestQuotesRu(flowed) + '»' + note : '“' + nestQuotes(flowed) + '”' + note;
      el.dataset.loaded = version;
      el.classList.remove('is-swapping');
    }).catch(function () {
      el.classList.remove('is-swapping');
    });
  }

  var liveVerseIo = null;

  /* Slots already read in some translation re-fetch as they come near the viewport,
     not all at once: a page of verses is dozens of chapters, and bolls.life turns a
     burst away. */
  function refreshLiveVerses() {
    var version = getVersion();
    liveVerseEls.forEach(function (el) {
      if (!el.dataset.loaded || el.dataset.loaded === version) return;
      if (liveVerseIo) liveVerseIo.observe(el);
      else swapVerse(el, version);
    });
  }

  function initLiveVerses() {
    liveVerseEls = Array.from(document.querySelectorAll('[data-verse]'));
    if (!liveVerseEls.length) return;
    /* A page can ship its verses written out in one translation (<html data-verse-baked="NIV">).
       A reader on that translation fetches nothing. */
    var baked = document.documentElement.getAttribute('data-verse-baked');
    if (baked) liveVerseEls.forEach(function (el) { el.dataset.loaded = baked; });
    if (!('IntersectionObserver' in window)) {
      liveVerseEls.forEach(function (el) {
        if (el.dataset.loaded !== getVersion()) swapVerse(el, getVersion());
      });
      return;
    }
    liveVerseIo = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        liveVerseIo.unobserve(entry.target);
        if (entry.target.dataset.loaded !== getVersion()) swapVerse(entry.target, getVersion());
      });
    }, { rootMargin: '600px 0px' });
    liveVerseEls.forEach(function (el) {
      if (el.dataset.loaded !== getVersion()) liveVerseIo.observe(el);
    });
  }

  /* ---------- boot ---------- */
  function initNavVersionPicker() {
    var wrap = document.getElementById('verpick');
    if (!wrap) return;
    var menu = wrap.querySelector('.verpick-menu');
    if (menu) menu.innerHTML = versionMenuHtml(tr('Verses read in', 'Стихи читаются в переводе'));
    wireVersionPicker(wrap, function () {
      refreshPinnedTooltip();
      refreshLiveVerses();
    });
  }

  function init() {
    var saved = lsGet(VERSION_KEY);
    if (saved && VERSIONS.some(function (v) { return v.code === saved; })) ACTIVE_VERSION = saved;
    ensureScrollBehaviourCss();
    document.querySelectorAll('[data-autolink]').forEach(function (el) { autoLink(el); });
    initTooltip();
    initNavVersionPicker();
    initLiveVerses();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  /* Small public surface for the miracles page (re-link after re-render). */
  window.FaithScripture = {
    autoLink: autoLink,
    linkRefsHtml: linkRefsHtml,
    refLink: refLink,
    getVersion: getVersion,
    refreshLiveVerses: refreshLiveVerses
  };
})();
