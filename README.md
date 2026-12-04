# Vault Atlas site

Static website for Vault Atlas, an unofficial Fallout 76 companion for iOS. This repository is the public landing, support, and privacy pages. The iOS app is not in this tree.

GitHub Pages publishes it at https://dedwebs.github.io/vaultatlas-site/.

## Pages

- `index.html` — forwards to the Vault Atlas page on NixonMade, https://nixonmade.com/vault-atlas/. That is the main product page now.
- `b/index.html` — shared-build page that the app's build links open.
- `support.html` — support page. Contact is `info@nixonmade.com`, plus App Store Connect / TestFlight feedback. It also has short notes on the Theorycraft Pack (one-time unlock for Weapons Caps-Check and Perk Loadout; Restore Purchases from Builds or More), data accuracy (offline packs and estimates can lag live patches), a link to the privacy policy, and a disclaimer that the app is fan-made and not affiliated with Bethesda Softworks, ZeniMax Media, or Microsoft.
- `privacy.html` — privacy policy, last updated July 30, 2026. It says the app is offline-first and does not require an account for core features; that saved builds, favorites, recent searches, fishing progress markers, and cached wiki lookups are stored on the device; that online lookup requests publicly available wiki or community pages and may cache the result; that Theorycraft Pack purchases are handled by Apple In-App Purchase; and that the current build does not include third-party advertising SDKs or analytics trackers.

Those privacy and support statements describe the app. This repository only hosts the pages.

## Structure

Pages share `assets/site.css`, which uses the same Pip-Boy colors as nixonmade.com/vault-atlas/. `b/index.html` has a small script that reads the build from the link. There is no package manifest, bundler, or build script. The only other content is the live feed in `feed/` and its validator in `scripts/`.

`.nojekyll` is an empty file so GitHub Pages serves the files as-is and does not run Jekyll.

`.github/workflows/pages.yml` is the only deploy configuration in the repo.

## Live feed

The Vault Atlas iOS app reads its NOW LIVE data (events, current season, weekly nuke codes) from:

https://dedwebs.github.io/vaultatlas-site/feed/now-live.json

- **Who updates it:** a scheduled Claude routine opens a pull request from `claude/feed-update` with the new data. `.github/workflows/feed-automerge.yml` squash-merges it and redeploys Pages when the PR changes only `feed/now-live.json` and passes `validate_feed.py` and `feed_sanity.py` (newer `updatedAt`, same schema version, no expired nuke codes, https sources, size limits). Any other PR, or a feed that fails a check, waits for a human.
- **Caching:** Pages sits behind a CDN and its cache headers cannot be changed. Expect a merged update to reach the app after about 10 minutes.
- **Hosting:** `.nojekyll` keeps Jekyll from touching the file, and Pages serves `.json` as `application/json`.
- **Schema:** `feed/now-live.schema.json` mirrors `LiveCommunityFeed.swift` in `dedwebs/VaultAtlas`. Dates are ISO8601 with offset, or `YYYY-MM-DD` (America/New_York midnight). Event `end`, season `endEstimate` and `nukeCodes.validTo` are exclusive.
- **CI:** `.github/workflows/validate-feed.yml` runs on every PR and push. Besides the schema it checks unique event ids, `end > start`, `updatedAt` at most a day in the future, nuke codes that are all 8 digits or all empty, and `validTo > validFrom` when both are set.

Validate locally:

```sh
pip install jsonschema
python3 scripts/validate_feed.py
```

## Run locally

No install or build step. Open `index.html` in a browser, or serve this directory with any static file server. The pages link to each other with relative URLs, so either works.

## Deploy

A push to `main` runs `.github/workflows/pages.yml` (`Deploy Pages`). The job checks out the repo, runs `actions/configure-pages`, uploads the repository root (`path: .`) as the Pages artifact, and deploys it with `actions/deploy-pages`. There is no compile step.

Pages for this repo is set to build from that workflow (branch `main`, path `/`). There is no `CNAME` file, and no custom domain is configured.
