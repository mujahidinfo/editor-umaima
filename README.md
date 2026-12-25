# Editor Umaima

One-page site for a faceless Reels editor. Built with [Astro](https://astro.build).

Needs Node 22.23.4 or newer.

```bash
npm install
npm run dev      # http://localhost:4321/editor-umaima
npm run build    # type-check, then write dist/
```

- Contact details, links and the portfolio film: `src/site.ts`
- Page sections: `src/components/`, in order in `src/pages/index.astro`
- Colours and shared styles: `src/styles/global.css`
- Art: `src/assets/`, original renders made in Blender with the scripts in `art/`

## Publishing

`.github/workflows/deploy.yml` builds and publishes every push to `main`. In the
repository settings, under Pages, set the source to **GitHub Actions** once.
The address and folder come from the Pages settings. For local builds they
default to the values in `astro.config.mjs`.
