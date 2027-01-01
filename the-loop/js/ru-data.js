/* Russian payload for the strings content.js and main.js own. A no-op on the English page.
   put() merges by key and index and throws on any mismatch, so a changed English table
   cannot silently pair with the wrong Russian. */
(function () {
  if (document.documentElement.getAttribute("data-lang") !== "ru") return;
  var C = window.CONTENT;
  if (!C) throw new Error("ru-data.js: CONTENT missing (load it after content.js)");

  function put(en, ru, path) {
    if (Array.isArray(en)) {
      if (!Array.isArray(ru) || ru.length !== en.length) throw new Error("ru-data.js: length mismatch at " + path);
      ru.forEach(function (v, i) { if (typeof en[i] === "string") en[i] = v; else put(en[i], v, path + "[" + i + "]"); });
      return;
    }
    var a = Object.keys(en).sort().join("|"), b = Object.keys(ru).sort().join("|");
    if (a !== b) throw new Error("ru-data.js: key mismatch at " + path + "\n" + a + "\n" + b);
    Object.keys(en).forEach(function (k) {
      if (typeof en[k] === "string") en[k] = ru[k]; else put(en[k], ru[k], path + "." + k);
    });
  }

  var RU = {
    reroutes: {
      "scrolling": "холодильник", "porn": "лента", "food": "покупки", "a drink": "работа",
      "work": "одобрение", "approval": "работа", "shopping": "еда", "gaming": "лента"
    },
    needLines: {
      "rest": "Спишь, а усталость всё равно не проходит.",
      "comfort": "Просто хочется, чтобы хоть раз было мягко.",
      "worth": "Тихий подсчёт на фоне всего остального: <em>достаточно ли я хорош?</em>",
      "closeness": "Вокруг полно людей. И никто тебя по-настоящему не знает.",
      "safety": "Всё время ждёшь, что сейчас что-то случится.",
      "joy": "Всё работает. И ничего не поёт."
    },
    agentFineprint: {
      "scrolling": { promise: "побыть где-нибудь не здесь", delivery: "ты не здесь, минут на одиннадцать", price: "сначала сон, потом внимание" },
      "porn": { promise: "близость, в которой тебя никто не узнает", delivery: "ярко, минут на одиннадцать", price: "настоящая близость всё дальше" },
      "food": { promise: "утешение, которое можно взять в руки", delivery: "тепло, минут на одиннадцать", price: "потом утешать надо уже из-за еды" },
      "a drink": { promise: "всё вокруг потише", delivery: "мир помягче, минут на одиннадцать", price: "завтра, и с процентами" },
      "work": { promise: "доказать, что ты чего-то стоишь", delivery: "всё летит вперёд, минут на одиннадцать", price: "отдыхать уже стыдно, как будто ты в долгу" },
      "approval": { promise: "приговор: с тобой всё хорошо", delivery: "внутри тепло, минут на одиннадцать", price: "твоё настроение теперь в чужих руках" },
      "shopping": { promise: "новая жизнь с доставкой", delivery: "радость от новенького, минут на одиннадцать", price: "проходит раньше, чем спишутся деньги" },
      "gaming": { promise: "мир, где можно победить", delivery: "новый уровень, минут на одиннадцать", price: "а жизнь на паузу не ставится" }
    },
    nodeLabels: {
      personal: {
        pain: { main: "боль", sub: "нет {need}" },
        craving: { main: "тяга", sub: "очень хочется" },
        behavior: { main: "{agent}", sub: "выход" },
        relief: { main: "облегчение", sub: "~11 минут" },
        shame: { main: "стыд", sub: "счёт" }
      },
      earning: {
        pain: { main: "хватит?", sub: "вопрос" },
        craving: { main: "докажи", sub: "тяга" },
        behavior: { main: "старайся", sub: "работа" },
        relief: { main: "овации", sub: "приятно" },
        shame: { main: "прошло", sub: "снова счёт" }
      }
    },
    achievements: ["Отличные оценки.", "Повышение.", "Марафон.", "Тебе аплодируют.", "«Тебя не узнать!»", "Ни одного пропуска."],
    spiralCaption: "боль → несёшь, а не прячешь → источник утоляет → доверия больше → плод",
    names: {
      need: { "rest": "отдыха", "comfort": "утешения", "worth": "значимости", "closeness": "близости", "safety": "опоры", "joy": "радости" },
      bindNeed: { "rest": "отдыха", "comfort": "утешения", "worth": "значимости", "closeness": "близости", "safety": "безопасности", "joy": "радости" },
      agent: { "scrolling": "лента", "porn": "порно", "food": "еда", "a drink": "выпивка", "work": "работа", "approval": "одобрение", "shopping": "покупки", "gaming": "игры" }
    },
    ui: {
      fridge: "холодильник",
      exit: "выход",
      newExit: "новый выход",
      meta: "кругов: {n} · облегчения всё меньше · стыда всё больше",
      runLabels: ["Запустить петлю", "Ещё раз", "Снова", "Снова", "Ты уже знаешь дорогу"],
      willAgain: "Ещё раз силой воли",
      willKnows: "Этот приём петля уже знает",
      received: "принято"
    }
  };

  ["reroutes", "needLines", "agentFineprint", "nodeLabels", "achievements", "spiralCaption", "names", "ui"].forEach(function (k) {
    if (typeof C[k] === "string") C[k] = RU[k]; else put(C[k], RU[k], k);
  });
})();
