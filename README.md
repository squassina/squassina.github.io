# Ricardo Squassina Lee — Personal Website

Personal portfolio and professional profile built with Jekyll and the [al-folio](https://github.com/alshedivat/al-folio) starter/runtime.

## Local development

Requirements: Ruby 3.3+ and Bundler.

```bash
bundle install
bundle exec jekyll serve
```

Open http://localhost:4000.

## Build

```bash
JEKYLL_ENV=production bundle exec jekyll build
```

The generated website is written to `_site/`.

## Languages and information architecture

- Portuguese (Brazil): `/`, `/career/`, `/projects/`, `/open-source/`, `/articles/`, `/contact/`
- English: the same paths under `/en/`

The site navigation is ordered as Home, Experience, Selected Work, Open Source, Thinking & Methods, and Contact. The Thinking & Methods section uses the existing `/articles/` routes. Sources and article images live in `articles/` and `assets/img/articles/`.

Every page sets `lang` in its front matter; `_includes/lang-urls.liquid` derives the paired URL for the language switch and `hreflang` tags. The new Open Source page has matching PT-BR and EN routes.

`_includes/metadata.liquid` and `_includes/footer.liquid` override the `al_folio_core` 1.0.15 versions; re-check them when upgrading the theme gem.

## Deployment

Pushes to `master` build and deploy the site via `.github/workflows/pages.yml` (GitHub Pages source must be set to "GitHub Actions"). `master` is protected: changes go through a pull request, where `.github/workflows/al-folio-preview.yml` runs the required `build` check.

The contact form posts to a Cloudflare Worker whose URL comes from the `WORKER_ENDPOINT_URL` repository variable, injected into `_config.yml` at build time.

## Theme

This site uses the al-folio v1 runtime through the `al_folio_core` and `al_icons` Ruby gems. See the upstream project documentation for setup and customization.
