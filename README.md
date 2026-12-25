# Editor Umaima

One-page site for a faceless Reels editor. Built with [Astro](https://astro.build).

Needs Node 22.23.4 or newer.

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # type-check, then write dist/
```

- Contact details, links and the portfolio film: `src/site.ts`
- Page sections: `src/components/`, in order in `src/pages/index.astro`
- Colours and shared styles: `src/styles/global.css`
- Pictures: `src/assets/ig/`, cut out from the covers on @editor.umaima. `art/` and the
  other files in `src/assets/` belong to the previous design and are not used

## Publishing

Hosted on [Vercel](https://vercel.com). Import this repository once and keep the
detected Astro settings (build `npm run build`, output `dist`). Every push to
`main` then goes live. Share links use the production domain automatically.
