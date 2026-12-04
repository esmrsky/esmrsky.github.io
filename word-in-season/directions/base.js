/* Shared behavior for the three direction previews: theme, the camp, the
   scripture layer, and one "in view" signal the directions animate from.
   Nothing here hides content: every animated element reads correctly in its
   resting state, and .on only adds motion on top. */
(function(){
"use strict";
var d = document, root = d.documentElement;
var $ = function(s, r){ return (r || d).querySelector(s); };
var $$ = function(s, r){ return [].slice.call((r || d).querySelectorAll(s)); };
function esc(s){ return String(s == null ? "" : s).replace(/[&<>"]/g, function(c){ return { "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;" }[c]; }); }
var save = function(k, v){ try { localStorage.setItem(k, v); } catch(e){} };
var load = function(k){ try { return localStorage.getItem(k); } catch(e){ return null; } };
window.WIS = { $: $, $$: $$, esc: esc, still: function(){ return matchMedia("(prefers-reduced-motion: reduce)").matches; } };

/* ---- theme ---------------------------------------------------------------- */
var tb = $("#themeBtn");
if (tb) tb.addEventListener("click", function(){
  var dark = root.getAttribute("data-theme") ? root.getAttribute("data-theme") === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  var next = dark ? "light" : "dark";
  root.setAttribute("data-theme", next); save("word-in-season-theme", next);
});

/* ---- in view: .on is added once an [data-anim] element reaches the screen -- */
var anims = $$("[data-anim]");
if ("IntersectionObserver" in window){
  var io = new IntersectionObserver(function(es){
    es.forEach(function(e){ if (e.isIntersecting){ e.target.classList.add("on"); io.unobserve(e.target); } });
  }, { rootMargin: "0px 0px -18% 0px", threshold: 0 });
  anims.forEach(function(el){ io.observe(el); });
} else anims.forEach(function(el){ el.classList.add("on"); });

/* ---- the camp (same as the live page) ------------------------------------- */
var CAMP_KEY = "word-in-season-camp";
var DAYS = [
  ["Write it slowly", "Copy it by hand, then read it out loud, slowly, three times. Which single word in it is the heaviest? Stay on that word.", "Reading puts the food in your mouth."],
  ["Mutter it", "Say it under your breath through the day, from memory, without looking: in the car, at the sink, walking in. Tonight, notice where it came back to you on its own.", "Hagah: the lion that will not let go of what it has."],
  ["Throw it together with today", "Pick one thing that happened today, a conversation, a worry, a silence. Hold the line up against it. What does the line say about that?", "Mary pondered: put side by side (Luke 2:19)."],
  ["Pray it back", "Turn the line into a prayer in your own words. If it is a promise, thank him for it. If it is a command, ask for help with it. If it is a question, ask it.", "Prayer tastes it."],
  ["Do one thing", "If this line were completely true, what would you do differently today? Make it one plan with a when in it: “When ___ happens today, I will ___.” Then do it.", "Not a forgetful hearer (James 1:25). Plans that name a when and a what are far more likely to get done."],
  ["Stay in the bitter part", "Where does the line push against you? What part of it would you rather it didn't say? Sit there for a few minutes without fixing anything.", "Sweet in the mouth, bitter in the belly (Revelation 10:10)."],
  ["Manna or jar?", "Is the line still alive, or has it gone quiet and become normal? If it is still alive, keep camping. If it has become yours, write it on your jar list and tell one person what it did.", "One omer kept for the generations (Exodus 16:33)."]
];
function campGet(){ try { return JSON.parse(load(CAMP_KEY) || "null"); } catch(e){ return null; } }
function campPut(c){ save(CAMP_KEY, JSON.stringify(c)); }
function dayIndex(c){
  var start = new Date(c.start), now = new Date();
  start.setHours(0,0,0,0); now.setHours(0,0,0,0);
  return Math.max(0, Math.round((now - start) / 864e5));
}
var view = null;
function campRender(){
  var c = campGet();
  $("#campStart").hidden = !!c; $("#campOn").hidden = !c;
  if (!c) return;
  var today = dayIndex(c);
  if (view == null) view = Math.min(today, 6);
  $("#campShow").textContent = "“" + c.line + "”";
  $("#campDays").innerHTML = DAYS.map(function(_, i){
    return '<li><button type="button" data-day="' + i + '" class="' + (c.done[i] ? "done" : "") + '" aria-current="' + (i === view) + '" aria-label="Day ' + (i + 1) + (c.done[i] ? ", done" : "") + '">' + (i + 1) + '</button></li>';
  }).join("");
  var p = DAYS[view];
  $("#campPrompt").innerHTML = '<h4>Day ' + (view + 1) + ' · ' + esc(p[0]) + '</h4><p>' + esc(p[1]) + '</p><p class="why">' + esc(p[2]) + '</p>';
  var b = $("#campDone"); b.setAttribute("aria-pressed", String(!!c.done[view])); b.textContent = c.done[view] ? "Done ✓" : "Mark day " + (view + 1) + " done";
  var started = new Date(c.start);
  var M = ["January","February","March","April","May","June","July","August","September","October","November","December"];
  $("#campFine").textContent = "Started " + M[started.getMonth()] + " " + started.getDate() + ". " + (today > 6 ? "The week is over. Keep going as long as the line is alive." : "Today is day " + (today + 1) + ".") + " Saved only in this browser.";
}
if ($("#camp")){
  $("#campGo").addEventListener("click", function(){
    var v = $("#campLine").value.trim();
    if (!v){ $("#campLine").focus(); return; }
    campPut({ line: v.slice(0, 600), start: new Date().toISOString(), done: [false,false,false,false,false,false,false] });
    view = null; campRender();
  });
  $("#campDays").addEventListener("click", function(e){
    var b = e.target.closest("button[data-day]"); if (!b) return;
    view = +b.dataset.day; campRender();
  });
  $("#campDone").addEventListener("click", function(){
    var c = campGet(); if (!c) return;
    c.done[view] = !c.done[view]; campPut(c); campRender();
  });
  $("#campReset").addEventListener("click", function(){
    if (!confirm("Clear this line and start a new one?")) return;
    try { localStorage.removeItem(CAMP_KEY); } catch(e){}
    view = null; $("#campLine").value = ""; campRender(); $("#campLine").focus();
  });
  campRender();
}

/* ---- the scripture layer -------------------------------------------------- */
var S = window.EsmrskyScripture;
if (S){
  S.init({ key:"word-in-season", scan:"#read", versions:["NIV","NASB","NLT","KJV","TPT"] });
  var pickHost = d.getElementById("pickerHost");
  if (pickHost){ pickHost.innerHTML = S.pickerHtml("Bible translation"); S.wirePicker(pickHost, "Verses read in"); }
}
})();
