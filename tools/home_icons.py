"""One small line icon per piece on the shelved home (24x24, drawn in strokes).

ICON maps a page's slug to an icon name; ICONS holds the drawings. A page
with no entry gets its shelf's icon (SHELF_ICON), so a new piece never shows
an empty chip.
"""

ICONS = {
    "rings": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5.2"/><circle cx="12" cy="12" r="1.4" class="f"/>',
    "through": '<path d="M2.5 12h19"/><circle cx="6" cy="12" r="2.2" class="f"/><circle cx="12" cy="12" r="2.2" class="f"/><circle cx="18" cy="12" r="2.2" class="f"/><path d="M6 6.5v2M12 5v3.5M18 6.5v2M6 15.5v2M12 15.5v3.5M18 15.5v2"/>',
    "audit": '<circle cx="10.5" cy="10.5" r="6.8"/><path d="m15.6 15.6 5 5M7.6 10.7l2.1 2.1 3.7-4.2"/>',
    "needle": '<path d="M20.5 3.5 8 16"/><path d="M18.2 3.6c1-1 2.6-.9 2.9-.6.3.3.4 1.9-.6 2.9"/><path d="M8 16c-2.2 2.2-5 1.4-5-.6s2.6-2.6 4-1c1.6 1.8-.2 5.1-3.4 6.1"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 16.8l-5.4 2.9 1.1-6.1-4.5-4.2 6.1-.8z"/>',
    "bubble": '<path d="M4 5.5h16v10.2H10.5L6 19.5v-3.8H4z"/><path d="M8 9.4h8M8 12.2h5"/>',
    "ear": '<path d="M7 9.2a5 5 0 0 1 10 0c0 3-2.6 3.7-3.4 6-.6 1.8-1.6 3.3-3.6 3.3-1.5 0-2.6-1-2.6-2.4"/><path d="M10 9.6a2 2 0 0 1 4 0c0 1.3-1.3 1.6-1.6 2.6"/>',
    "door": '<path d="M6 21V4.5L15 3v18"/><path d="M15 5h3v16M4 21h16"/><circle cx="12.2" cy="12.5" r=".9" class="f"/>',
    "sinai": '<path d="M2.5 20 9.5 8l3.5 5.5 2.5-3.5 6 10z"/><path d="M8.5 5.2c.4-1.5 2.6-1.6 3.1-.2.9-.6 2.4-.1 2.4 1.2"/>',
    "scales": '<path d="M12 3.5v17M8 20.5h8M4.5 7h15M12 5.5l-7.5 1.5M12 5.5l7.5 1.5"/><path d="m4.5 7-2.5 6h5zM19.5 7 17 13h5z"/>',
    "orbit": '<circle cx="12" cy="12" r="3.4" class="f"/><ellipse cx="12" cy="12" rx="9.5" ry="4" transform="rotate(-24 12 12)"/><circle cx="19.6" cy="7.6" r="1.3" class="f"/>',
    "gather": '<circle cx="12" cy="12" r="2.4" class="f"/><circle cx="12" cy="4" r="1.6"/><circle cx="19" cy="8" r="1.6"/><circle cx="19" cy="16" r="1.6"/><circle cx="12" cy="20" r="1.6"/><circle cx="5" cy="16" r="1.6"/><circle cx="5" cy="8" r="1.6"/>',
    "gift": '<rect x="3.5" y="9" width="17" height="4" rx=".8"/><path d="M5 13v7.5h14V13M12 9v11.5"/><path d="M12 9c-1.4-3.6-5.6-4.6-5.6-2.2 0 1.6 3 2.2 5.6 2.2zM12 9c1.4-3.6 5.6-4.6 5.6-2.2 0 1.6-3 2.2-5.6 2.2z"/>',
    "sprig": '<path d="M5 20.5C9 16 12 10 19 3.5"/><path d="M9.2 14.6c-3.2.2-5-1.4-5.2-4 3-.4 4.9 1.1 5.2 4zM12.4 10.4c-.6-3 .6-5.3 3.2-6.1.8 2.8-.4 5.1-3.2 6.1zM14 9.4c2.8-1.3 5.2-.7 6.5 1.6-2.6 1.4-5 .8-6.5-1.6z"/>',
    "chord": '<path d="M9 17.5V5.5l11-2v12"/><circle cx="6.5" cy="17.5" r="2.5"/><circle cx="17.5" cy="15.5" r="2.5"/><path d="M9 9.2l11-2"/>',
    "bars": '<path d="M3.5 20.5h17"/><rect x="5" y="12" width="3" height="8.5"/><rect x="10.5" y="7" width="3" height="13.5"/><rect x="16" y="3.5" width="3" height="17"/>',
    "vine": '<path d="M12 21V11M12 11C12 7 9 5 5.5 4.5M12 11c0-4 3-6 6.5-6.5M12 15c-1.8-2-4.4-2.4-6.6-1.6M12 15c1.8-2 4.4-2.4 6.6-1.6"/><circle cx="5" cy="4.3" r="1.5" class="f"/><circle cx="19" cy="4.3" r="1.5" class="f"/><circle cx="5" cy="13.6" r="1.3" class="f"/><circle cx="19" cy="13.6" r="1.3" class="f"/>',
    "rosette": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.6"/><path d="M12 3v6.4M12 14.6V21M3 12h6.4M14.6 12H21M5.6 5.6l4.6 4.6M13.8 13.8l4.6 4.6M18.4 5.6l-4.6 4.6M10.2 13.8l-4.6 4.6"/>',
    "transit": '<path d="M3 6h7c3 0 4 2 4 6s1 6 4 6h3"/><path d="M3 18h7c3 0 4-2 4-6"/><circle cx="7" cy="6" r="1.8" class="f"/><circle cx="7" cy="18" r="1.8" class="f"/><circle cx="14" cy="12" r="2.1" class="w"/>',
    "rooms": '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="M7.5 5v14M12 5v14M16.5 5v14M3 12h4.5M12 12h4.5"/>',
    "lineage": '<circle cx="12" cy="4.5" r="2"/><circle cx="6" cy="12" r="2"/><circle cx="18" cy="12" r="2"/><circle cx="3.8" cy="19.5" r="1.6"/><circle cx="9" cy="19.5" r="1.6"/><circle cx="18" cy="19.5" r="1.6"/><path d="M10.6 6 7.3 10.4M13.4 6l3.3 4.4M5.3 13.8l-1 4.2M6.8 13.8l1.6 4.2M18 14v4"/>',
    "depth": '<path d="M2.5 7c2 0 2-1.4 4-1.4S8.5 7 10.5 7s2-1.4 4-1.4 2 1.4 4 1.4 2-1.4 3-1.4"/><path d="M2.5 12c2 0 2-1.4 4-1.4S8.5 12 10.5 12"/><path d="M2.5 17c2 0 2-1.4 4-1.4S8.5 17 10.5 17"/><path d="M16 5.6v11.4"/><path d="m14 17 2 3.5 2-3.5z" class="f"/>',
    "terrain": '<path d="M2 19.5h20"/><path d="M2.5 19.5 7 11l4.5 8.5"/><path d="M10 19.5c1.2-2.6 2.6-4 4.2-4s2.8 1.4 3.8 4"/><path d="M15.5 8.5c0-1.4 1-2.5 2.5-2.5s2.5 1.1 2.5 2.5"/>',
    "near": '<circle cx="18" cy="12" r="2.2" class="f"/><path d="M13 7.4a6.5 6.5 0 0 1 0 9.2M9.2 4.6a10.5 10.5 0 0 1 0 14.8M5.4 2.8a13.8 13.8 0 0 1 0 18.4"/>',
    "hourglass": '<path d="M6 3h12M6 21h12M7.5 3c0 5 3.5 6 4.5 9-1 3-4.5 4-4.5 9M16.5 3c0 5-3.5 6-4.5 9 1 3 4.5 4 4.5 9"/><path d="M9.6 18.5c.6-1.4 1.4-2 2.4-2s1.8.6 2.4 2z" class="f"/>',
    "hand": '<path d="M8 13V5.6a1.4 1.4 0 0 1 2.8 0V12M10.8 11V4.4a1.4 1.4 0 0 1 2.8 0V11M13.6 11V5.4a1.4 1.4 0 0 1 2.8 0V12.4M16.4 12V8.2a1.4 1.4 0 0 1 2.8 0v5.6c0 4.2-2.6 7.2-6.6 7.2-2.8 0-4.4-1.2-6.2-3.8L4 14.4a1.5 1.5 0 0 1 2.4-1.7L8 14.6"/>',
    "keyhole": '<rect x="4.5" y="2.8" width="15" height="18.4" rx="7.5"/><circle cx="12" cy="10" r="2.4"/><path d="M11 12.2 10 17h4l-1-4.8"/>',
    "flame": '<path d="M12 21c-4 0-6.5-2.6-6.5-6.3 0-4.3 4-6 4.3-10.7 3 1.6 4.5 4.6 4.3 7.4 1-.6 1.6-1.8 1.8-3 2 1.6 2.6 4 2.6 6.3 0 3.7-2.5 6.3-6.5 6.3z"/><path d="M12 21c-1.8 0-3-1.2-3-2.9 0-2 2-3 2.6-4.8 1.6 1 2.6 2.6 2.6 4.4 0 2-.8 3.3-2.2 3.3z"/>',
    "wind": '<path d="M3 9h11.5a2.6 2.6 0 1 0-2.6-2.6"/><path d="M3 13h15.5a2.6 2.6 0 1 1-2.6 2.6"/><path d="M3 17h7"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="m15.8 8.2-2.4 5.2-5.2 2.4 2.4-5.2z"/><circle cx="12" cy="12" r=".9" class="f"/>',
    "inbox": '<path d="M3.5 13.5 6 5h12l2.5 8.5v5.5h-17z"/><path d="M3.5 13.5H8.5l1 2.2h5l1-2.2h5"/><path d="M12 2.5v8M9 7.8l3 3 3-3"/>',
    "heart": '<path d="M12 20.2S3.5 15.2 3.5 9.2A4.6 4.6 0 0 1 12 6.6a4.6 4.6 0 0 1 8.5 2.6c0 6-8.5 11-8.5 11z"/><path d="m12.6 7.4-1.6 3.4 2.4 1.4-1.6 3.6"/>',
    "signpost": '<path d="M12 21.5V2.5"/><path d="M12 5h7l2 2.2-2 2.2h-7M12 11.5H5l-2 2.2 2 2.2h7"/>',
    "gap": '<path d="M8.5 4H4v16h4.5M15.5 4H20v16h-4.5"/><path d="M11 12h2" class="dash"/>',
    "fork": '<path d="M8.5 2.5v8a3.5 3.5 0 0 0 7 0v-8"/><path d="M12 14v7.5"/><circle cx="12" cy="21.5" r=".2"/><path d="M5 5.5c-1 1-1 3 0 4M19 5.5c1 1 1 3 0 4"/>',
    "stopwatch": '<circle cx="12" cy="13.5" r="7.5"/><path d="M12 13.5V9.6M10 2.5h4M12 2.5V6M18.4 7.1l1.4-1.4"/>',
    "loop": '<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3"/><path d="M18.2 2.8v4.4h-4.4"/>',
    "drop": '<path d="M12 3c3.2 4 6 7.6 6 11a6 6 0 0 1-12 0c0-3.4 2.8-7 6-11z"/><path d="M9 15.2a3 3 0 0 0 3 3"/>',
    "arch": '<path d="M3.5 21V10a8.5 8.5 0 0 1 17 0v11"/><path d="M8 21v-9a4 4 0 0 1 8 0v9M2.5 21h19"/>',
    "hook": '<path d="M12 2.5v11.8a3.7 3.7 0 1 1-7.4 0v-1.6l2.4 2.2"/><circle cx="12" cy="2.5" r=".6"/><path d="M17.5 4.5l.6 1.4 1.4.6-1.4.6-.6 1.4-.6-1.4-1.4-.6 1.4-.6zM18.5 13l.4.9.9.4-.9.4-.4.9-.4-.9-.9-.4.9-.4z" class="f"/>',
    "moon": '<path d="M19.8 14.6A8.2 8.2 0 1 1 9.4 4.2a6.6 6.6 0 0 0 10.4 10.4z"/><path d="M16 3.5v3M14.5 5h3" />',
    "eye": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3.2"/><circle cx="13" cy="11" r=".9" class="f"/>',
    "sun": '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.4M12 19.1v2.4M2.5 12h2.4M19.1 12h2.4M5.3 5.3l1.7 1.7M17 17l1.7 1.7M5.3 18.7 7 17M17 7l1.7-1.7"/>',
    "plate": '<circle cx="12.5" cy="12" r="7"/><circle cx="12.5" cy="12" r="3.8"/><path d="M3 3.5v6.5M1.6 3.5v3.4a1.4 1.4 0 0 0 2.8 0V3.5M3 10v10.5M22 3.5c-1.6.6-2 3-2 6.5h2v10.5"/>',
    "curves": '<path d="M3 3v18h18"/><path d="M5.5 17C8 8 11 6 14 9s4.5 6 6.5 3.5"/><path d="M5.5 9c3 0 5 4 8.5 7.5 2 2 4 2 6.5 1.5"/>',
    "prism": '<path d="M12 3.5 20 18H4z"/><path d="M1.5 12.5 9.5 11"/><path d="m14.3 11.5 7.4-1.5M15 13l6.8.2M15.6 14.6l6.2 2"/>',
    "flask": '<path d="M9.5 3h5M10 3v6L4.4 18.6A1.6 1.6 0 0 0 5.8 21h12.4a1.6 1.6 0 0 0 1.4-2.4L14 9V3"/><path d="M7 14.5h10"/><circle cx="10.5" cy="17.5" r=".8" class="f"/><circle cx="14" cy="16.6" r=".6" class="f"/>',
    "blocks": '<rect x="3.5" y="13.5" width="7" height="7" rx=".8"/><rect x="13.5" y="13.5" width="7" height="7" rx=".8"/><rect x="8.5" y="3.5" width="7" height="7" rx=".8" transform="rotate(12 12 7)"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.4" class="f"/><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3"/>',
    "layout": '<rect x="3" y="3.5" width="18" height="17" rx="1.6"/><path d="M3 8.5h18M9 8.5v12M9 14.5h12"/>',
    "cycle": '<path d="M19.6 9.5A8 8 0 0 0 5.2 7.4M4.4 14.5a8 8 0 0 0 14.4 2.1"/><path d="M5 3v4.6h4.6M19 21v-4.6h-4.6"/>',
    "phone": '<rect x="6" y="2.5" width="12" height="19" rx="2.6"/><path d="M10.5 18.5h3"/><path d="M9 7.5h6M9 10.5h4"/>',
    "terminal": '<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="m6.5 9.5 3 2.5-3 2.5M11.5 15h6"/>',
    "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M13.6 4.5l-3.2 15"/>',
    "faders": '<path d="M6 3v18M12 3v18M18 3v18"/><rect x="4" y="13" width="4" height="3" rx=".8" class="f"/><rect x="10" y="6" width="4" height="3" rx=".8" class="f"/><rect x="16" y="10.5" width="4" height="3" rx=".8" class="f"/>',
    "twelve": '<circle cx="12" cy="12" r="3.2"/>' + "".join(
        f'<circle cx="{12 + 8.5 * __import__("math").cos(i * 0.5236):.2f}" cy="{12 + 8.5 * __import__("math").sin(i * 0.5236):.2f}" r="1.15" class="f"/>' for i in range(12)),
    "mirror": '<ellipse cx="12" cy="9.5" rx="6" ry="7.5"/><path d="M12 17v4.5M8.5 21.5h7"/><path d="M9.5 7c.6-1.5 1.6-2.3 3-2.6"/>',
    "map": '<path d="M3 6.5 8.5 4l7 2.5L21 4v13.5L15.5 20l-7-2.5L3 20z"/><path d="M8.5 4v13.5M15.5 6.5V20"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/>',
    "spiral": '<path d="M12 12.4c0-.8.8-1.2 1.4-1 1.2.4 1.2 2.2.2 3-1.6 1.2-4 .4-4.6-1.4-.8-2.4 1-4.8 3.4-5 3.2-.2 5.6 2.4 5.4 5.6-.2 3.8-3.6 6.4-7.4 6-4.4-.6-7.2-4.8-6.4-9.2.8-5 5.8-8 10.6-7"/>',
    "bolt": '<path d="M13.5 2.5 5 13.5h6.2L10 21.5l8.5-11h-6.2z"/>',
    "glass": '<path d="M8 2.5h8c.3 4.6-.8 8.4-4 9.2-3.2-.8-4.3-4.6-4-9.2zM12 11.7v8.8M8.5 21h7"/><path d="M8.3 6h7.4"/>',
}

ICON = {
    "the-whole": "rings", "throughline": "through", "what-held-up": "audit",
    "the-thread": "needle", "most-best-verses": "star", "the-word": "bubble", "faith": "ear",
    "salvation": "door", "fear-of-god-ii": "sinai", "judgment": "scales", "spirit-soul-body": "orbit", "downcast": "wind",
    "ecclesia": "gather", "given": "gift", "word-in-season": "sprig", "one-accord": "chord", "graded": "bars",
    "vine-and-branches": "vine", "rose-window": "rosette", "interchange": "transit", "eight-rooms": "rooms",
    "lineage": "lineage",
    "soundings": "depth", "three-territories": "terrain", "draw-near": "near", "father-inside-time": "hourglass",
    "firsthand": "hand", "inner-room": "keyhole", "same-fire": "flame", "something-in-the-air": "wind",
    "called": "compass", "voice-and-calling": "ear",
    "received": "inbox", "hurt-for": "heart", "pursue-or-wait": "signpost", "the-gap": "gap", "tuned": "fork",
    "two-hundred-milliseconds": "stopwatch",
    "the-loop": "loop", "one-shape": "drop", "architecture-of-desire": "arch", "bait-constellation": "hook",
    "sleep-rest-peace": "moon", "predicting-mind": "eye", "huberman": "sun", "how-not-eating-works": "plate",
    "the-curves-under-the-stages": "curves", "colour-of-middle-c": "prism",
    "feels-like-learning": "flask", "how-to-teach": "blocks", "focus": "target",
    "specimens": "layout", "never-done": "cycle", "app-playbook": "phone", "coding-agents-guide": "terminal",
    "code-school": "code", "soundlab-mixing-academy": "faders",
    "twelve": "twelve", "atlas-v3": "mirror", "atlas-v2": "map", "the-atlas": "globe", "best-verses-v0": "star",
    "fear-of-god": "sinai", "the-return": "spiral", "happy-heisenberg": "bolt", "quick-faraday": "glass",
}

SHELF_ICON = {
    "start": "rings", "scripture": "bubble", "church": "vine", "where": "compass", "calling": "compass",
    "heart": "heart", "loops": "loop", "mind": "eye", "learning": "flask", "making": "layout", "archive": "map",
}


def sprite():
    return ('<svg class="sprite" aria-hidden="true" focusable="false"><defs>'
            + "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items())
            + "</defs></svg>")
