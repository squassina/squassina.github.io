# Ricardo Squassina Lee — Personal Website

Personal portfolio and professional profile built with Jekyll. The site uses Jekyll with site-owned layouts, includes, styling, and browser behavior.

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

## Languages

- Portuguese (Brazil): `/`, `/career/`, `/projects/`, `/contact/`
- English: the same paths under `/en/`

Articles are available in Portuguese at `/articles/` and in English at `/en/articles/`. Sources and images live in `articles/` and `assets/img/articles/`. Every article page sets `en_only: false` so the language switch follows the standard paired URL.

Every page sets `lang` in its front matter; `_includes/lang-urls.liquid` derives the paired URL for the language switch and `hreflang` tags.

`_includes/metadata.liquid` preserves SEO metadata and language alternates. `_includes/header.liquid` and `_includes/footer.liquid` are site-owned.

## Deployment

Pushes to `master` build and deploy the site via `.github/workflows/pages.yml` (GitHub Pages source must be set to "GitHub Actions"). `master` is protected: changes go through a pull request, where `.github/workflows/al-folio-preview.yml` runs the required `build` check.

The contact form posts to a Cloudflare Worker whose URL comes from the `WORKER_ENDPOINT_URL` repository variable, injected into `_config.yml` at build time.

## Theme

The site is standalone Jekyll. Layouts, navigation, metadata, styling, and browser behavior are maintained in this repository; only the feed and sitemap plugins are used.
