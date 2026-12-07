# Rolling back the Dec 7, 2026 home switch

The new home went live at / on Dec 7, 2026. Before that, / was the classic grid,
which now lives here at /classic/ (moved with `git mv`, so its history follows).

To put the classic grid back at /:

1. In tools/build-home.py set `NEXT_IS_HOME = False`. The new design then builds
   to /home/next/ again as a noindex preview.
2. `git mv classic/index.html index.html`, then in it point the hreflang links
   and the EN/RU switch back at / and /ru/, drop the `noindex` line, and point
   the "Back to the new home" pill at /home/next/.
3. Run `python3 tools/build-home.py` and `python3 tools/build-ru.py`.

The commit that made the switch is the one titled "Home: the new design goes live at /".
