/* One line-icon family for the page, written into the document where this
   script tag sits, so icons are there on first paint. 24px grid, drawn with
   .ic's stroke; anything that needs a fill says so itself. */
(function(){
var I = {
  book:'<path d="M12 6.5C9.5 4.8 6.5 4.5 3 5.5v13c3.5-1 6.5-.7 9 1 2.5-1.7 5.5-2 9-1v-13c-3.5-1-6.5-.7-9 1z"/><path d="M12 6.5v13"/>',
  mark:'<path d="M7 3.5h10v17l-5-4-5 4z"/>',
  tent:'<path d="M2.5 20.5h19"/><path d="M4 20.5 12 6l8 14.5"/><path d="M12 6V3.5"/><path d="M9.6 20.5 12 16l2.4 4.5"/>',
  bread:'<path d="M5 20V11.2A4 4 0 0 1 7 4h10a4 4 0 0 1 2 7.2V20z"/><path d="M9.5 8.5 8.5 11M13 8.5 12 11M16.5 8.5 15.5 11"/>',
  tooth:'<path d="M7.5 3.5c-2.6 0-4 2-4 4.3 0 2.6 1.4 3.6 1.9 6.4.4 2.5.8 6.3 2.4 6.3 1.9 0 1.6-5 4.2-5s2.3 5 4.2 5c1.6 0 2-3.8 2.4-6.3.5-2.8 1.9-3.8 1.9-6.4 0-2.3-1.4-4.3-4-4.3-2 0-2.8 1-4.5 1s-2.5-1-4.5-1z"/>',
  drop:'<path d="M12 3.5c3.4 4.4 6 7.6 6 10.9a6 6 0 0 1-12 0c0-3.3 2.6-6.5 6-10.9z"/><path d="M9.2 14.6a2.9 2.9 0 0 0 2.4 2.6"/>',
  honey:'<path d="M8.4 5l3.64 2.1v4.2L8.4 13.4l-3.64-2.1V7.1z"/><path d="M15.68 5l3.64 2.1v4.2l-3.64 2.1-3.64-2.1V7.1z"/><path d="M12.04 11.3l3.64 2.1v4.2l-3.64 2.1-3.64-2.1v-4.2z"/><path d="M12.04 19.7v1.8"/>',
  wave:'<path d="M2.5 12h2.2l1.6-3.5 2.1 8 2.2-11 2.2 13 2.1-10 1.9 6 1.4-2.5h3.3"/>',
  overlap:'<circle cx="9" cy="12" r="5.6"/><circle cx="15" cy="12" r="5.6"/>',
  week:'<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 9.5h17M8 3v4M16 3v4"/><path d="M7.5 13.5h1M11.5 13.5h1M15.5 13.5h1M7.5 16.5h1M11.5 16.5h1"/>',
  pipe:'<path d="M2.5 8.5h19M2.5 15.5h19"/><path d="M5 12h2.5M10.5 12H13M16 12h2.5"/>',
  quill:'<path d="M19.5 3.5C12 5 8 10 6.5 17.5"/><path d="M19.5 3.5c.5 6-3.5 11-10 12.5"/><path d="M6.5 17.5 4.5 20.5"/>',
  flask:'<path d="M9 3.5h6M10 3.5v6.2L5 18.4A1.8 1.8 0 0 0 6.6 21h10.8a1.8 1.8 0 0 0 1.6-2.6L14 9.7V3.5"/><path d="M7.2 15h9.6"/>',
  gavel:'<path d="M10.5 6.5l4-4 7 7-4 4z"/><path d="M14 10 4.5 19.5"/><path d="M3 21.5h8"/>',
  shield:'<path d="M12 3.2 19 6v5.6c0 4.4-2.9 7.6-7 9.2-4.1-1.6-7-4.8-7-9.2V6z"/><path d="M9 12l2.2 2.2L15.5 10"/>',
  robe:'<path d="M9.3 3 4.4 5.4 2 13l3.1.8L7.2 8.8 5.4 21.4h13.2L16.8 8.8l1.9 5 3.1-.8-2.4-7.6L14.7 3c-.6 1.3-1.6 2-2.7 2s-2.1-.7-2.7-2z"/><path d="M6.7 12.6h10.6" opacity=".55"/>',
  stain:'<path d="M9.3 3 4.4 5.4 2 13l3.1.8L7.2 8.8 5.4 21.4h13.2L16.8 8.8l1.9 5 3.1-.8-2.4-7.6L14.7 3c-.6 1.3-1.6 2-2.7 2s-2.1-.7-2.7-2z"/><path d="M6.7 12.6h10.6" opacity=".55"/><circle cx="10.4" cy="15" r="1" fill="currentColor" stroke="none"/><circle cx="13.6" cy="17.6" r="1.2" fill="currentColor" stroke="none"/><circle cx="13.4" cy="10.8" r=".7" fill="currentColor" stroke="none"/>',
  ember:'<path d="M12 3.5c.8 3 4.8 4.8 4.8 9.5a4.8 4.8 0 0 1-9.6 0c0-2 1-3.4 2-4.3 0 1.9.9 2.8 1.9 2.8 0-2.9-1.1-4.6.9-8z"/>',
  speech:'<path d="M4.5 5h15a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H10l-4.5 3.5V16h-1a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1z"/>',
  ear:'<path d="M7 9.5a5.5 5.5 0 0 1 11 0c0 3.2-3 4.2-3 7.2a3 3 0 0 1-5.6 1.5"/><path d="M10.2 10a2.3 2.3 0 0 1 4.6 0c0 1.6-1.8 2-1.8 3.5"/>',
  check:'<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  arrow:'<path d="M5 12h14M13 6l6 6-6 6"/>',
  scales:'<path d="M12 4v16M7.5 20h9M4.5 7h15"/><path d="M4.5 7 2 13a2.5 2.5 0 0 0 5 0z"/><path d="M19.5 7 17 13a2.5 2.5 0 0 0 5 0z"/>',
  sunrise:'<path d="M2.5 16h19"/><path d="M6.5 16a5.5 5.5 0 0 1 11 0"/><path d="M12 5.5v2.3M5.4 8.7l1.5 1.5M18.6 8.7l-1.5 1.5"/>',
  question:'<circle cx="12" cy="12" r="9"/><path d="M9.6 9.5a2.5 2.5 0 1 1 3.4 2.3c-.7.3-1 .8-1 1.5v.7"/><path d="M12 17h.01"/>',
  link:'<path d="M14 4h6v6M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
  sprout:'<path d="M12 21v-8.5"/><path d="M12 12.5c0-4.2 2.8-6.6 7-6.6 0 4.2-2.8 6.6-7 6.6z"/><path d="M12 14.6c0-3.3-2.3-5.3-5.8-5.3 0 3.3 2.3 5.3 5.8 5.3z"/>',
  cairn:'<ellipse cx="12" cy="18.6" rx="7.5" ry="2.4"/><ellipse cx="12" cy="13.4" rx="5.4" ry="2.2"/><ellipse cx="12" cy="8.6" rx="3.6" ry="1.9"/><ellipse cx="12" cy="4.6" rx="2" ry="1.4"/>',
  hush:'<circle cx="12" cy="12" r="9"/><path d="M8.5 14.5h7"/><path d="M8.5 9.5h.01M15.5 9.5h.01"/>'
};
var s = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>';
for (var k in I) s += '<symbol id="i-' + k + '" viewBox="0 0 24 24">' + I[k] + '</symbol>';
s += '</defs></svg>';
var me = document.currentScript;
if (me) me.insertAdjacentHTML("afterend", s); else document.body.insertAdjacentHTML("afterbegin", s);
})();
