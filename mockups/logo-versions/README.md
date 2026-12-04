# Logo versions

Versions of the in-app logo (`docs/icon.svg`, the same drawing as `LOGO` in `src/hub.html`). Open
`index.html` to compare them; `versions.json` has the one-line note for each. Nothing here is used by the app.

Rebuild (from `mockups/logo-versions/`; needs `pip install fonttools brotli` and the Barlow Semi Condensed
600 font, e.g. from `npm pack @fontsource/barlow-semi-condensed`):

    python3 tools/gen.py . <path>/barlow-semi-condensed-latin-600-normal.woff
    python3 tools/page.py .

`gen.py` checks that it redraws `docs/icon.svg` exactly before writing anything, so every version shares the
original's geometry.
