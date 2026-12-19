# schloerke.github.io

Personal site for Barret Schloerke, served by GitHub Pages at schloerke.com (`CNAME`).
Other repos under `schloerke/` are served as `schloerke.com/<repo>/` (e.g. talk slides).

**Keep this file current.** When you add a feature, data source, script, make target,
or change an approach below, update this file in the same change.

## Design

- Simple like hadley.nz: one column, plain prose, system fonts, no framework.
- Data-rich like samuelbharti.com: stats and small charts, all driven by the JSON files in `data/`.
- No build step for the page. `index.html` holds all markup, CSS, and JS.
  The one generated part: `scripts/build_html.py` (`make html`, also run by `make data`) writes plain rows
  (linked title, description, venue, date; empty icon cells; each package's epics as an open row with its dates
  in a `time.track`) from `data/` and `cv/cv.json` into each table's
  `<tbody>`, one row per line, so crawlers that don't run JS (most AI ones) see the content.
  The JS clears each `<tbody>` before rendering, so a new table must do that too.
  Edit the rest of `index.html` by hand, but not inside those `<tbody>`s. After editing `cv/cv.json`, run `make html`:
  `cv.yml` fails the PR if the rows are stale.
- Colors are CSS custom properties in `:root` using `light-dark()`. They follow the system
  by default; the button in the page's top-right corner cycles system (◐) → light (☀) → dark (☾), setting `data-theme` on `<html>` and saves it in `localStorage.theme`.
  Link/accent blue must stay **WCAG AAA (≥ 7:1)** against `--bg` in both modes.
  Current ratios are noted in comments next to the variables. Recheck them when changing colors.
- Charts follow the dataviz skill: one hue, thin 2px lines, a hover tooltip on every mark
  (shared `#tip`, driven by `data-tip`), each sparkline scaled to itself.

## Data pipeline

`scripts/build_data.py` (stdlib only, run with `uv`) writes one file per section to `data/`, and
only rewrites files whose contents changed. The page fetches each file on its own.
Each file puts one list item or top-level key per line (`dump()`), so a changed row is a one-line diff.

- `summary.json`: `updated`, `merged_prs` / `repos` totals since `SINCE` (shown at the top of the
  "since 2018" dialog, so they cover the same years), `reviewed_prs` (others' PRs I reviewed or commented on
  since `SINCE`, one `commenter:` search; shown on the CV and resume), and `years` (the contribution calendars).
  The account-wide searches add `is:public` (per-repo ones only hit public repos already): a local run uses your own token, which also sees private repos, and their names
  must stay off the site (the nightly run's Actions token only sees public ones).
  The package / other tables still count merged PRs from every year.
- `merged_prs.json`: `{year: {repo: merged PRs}}` from GitHub search, one query per month
  (search caps results at 1000, and 2026 alone passed it). The page doesn't read it; it is a cache so each run only
  searches this year and last year. Delete it to refetch every year (e.g. a repo went private).
- `packages.json`: repos with ≥ `MIN_PRS` merged PRs that contain an R package (`DESCRIPTION`,
  `pkg-r/DESCRIPTION`), a Python package (`pyproject.toml`, `pkg-py/pyproject.toml`, `setup.cfg`),
  or a TypeScript package (non-private `package.json` / `pkg-js/package.json` that mentions `typescript`).
  Monthly downloads for the last 6 full months come from cranlogs (R), pypistats (Python), or npm.
  The table shows them as a sparkline under a "Downloads (6m)" header that sorts by the last month
  (there's no separate count column; the count is in visually hidden text and the hover tooltips).
  `role` is maintainer / author / contributor: R `cre` / `aut` in `Authors@R`, Python
  `maintainers` / `authors`, npm `maintainers` / `author`. Every package in a repo gets the
  strongest role found in any of its manifests (e.g. shinyreact's `cre` in R covers its npm package).
  Hand overrides live at the top of the script: `HIDE` (repos to leave out, e.g. react-ace) and
  `ROLE` (a minimum role when the manifests don't list you, e.g. py-shiny → author).
  6 months because pypistats keeps only 180 days. A package counts as published if it has
  any downloads in that window, including the current month, so new releases show as "new".
  `reviews` per package: search count of `reviewed-by:schloerke -author:schloerke` in that repo, shown in the tooltip on the PRs count.
  `feedstock` is the `conda-forge/<name>-feedstock` repo for Python packages, if one exists
  (`py-<name>`, then `<name>`). R packages are skipped on purpose.
  `homepage` is the GitHub repo's website field (pkgdown / docs site), or null.
  `description` is the package's own one-liner: R `Title:`, Python `description`, npm `description`,
  falling back to the GitHub repo description. The page shows it in small text right after the package name,
  wrapping within the cell (a column of its own was too narrow). `role` is kept in the data but no longer shown.
  `logo` is the repo's pkgdown hex (`man/figures/logo.{svg,png}`, then under `pkg-r/`) as a raw.githubusercontent URL, or null.
  Every package in a repo shares its logo (e.g. `@posit/shiny` in rstudio/shiny), and a Python package with none
  borrows the R package of the same name's (py-shiny → shiny). `LOGO` (top of the script) hand-maps a repo
  to a logo URL when it has no hex at those paths (chatlas, narwhals, brand-yml).
  It is shown in the left margin while the package row or its epics row is hovered, centered on the package row,
  the same way as post images (the `<img>` sits in the first cell).
  The table's first columns are icons: the language icon (links to CRAN / PyPI / npm), then GitHub (octocat)
  and homepage (Lucide globe, stroke 1.5, scaled to the octocat's height). The package name after them is plain `<code>`.
  `feedstock` is fetched but not shown for now (the conda-forge anvil icon was removed; it's in git history).
  `epics` (only on packages listed in `scripts/epics.toml`): big pieces of work, hand-written there
  (first drafted from LinkedIn projects). Each has a `match` regex that is run against the titles of
  my merged PRs in the repo (one search per repo that has epics), plus optional `since` / `until` months
  to drop stray matches. The shown `start` / `end` months and `prs` count come from the PRs that match.
  GitHub search can't do this itself: it allows only 5 `OR`s and matches words loosely. An epic with no
  matches gets skipped and a warning is printed. In the table, a ▸ in its own first column (or a click
  anywhere on the row outside its links; such rows highlight on hover) opens a row listing its epics, newest first. Each epic has a bar on a small timeline, styled like the talks timeline. A package's
  epics share one scale (whole years, at most ~4 year labels), and the dates (ISO `YYYY-MM`) appear in the tooltip and in visually hidden text. The "Show all" CSS counts rows with `:nth-child(n+13 of :not(.epics))`.
- `other.json`: every other public repo with ≥ `MIN_PRS` merged PRs (not a listed package's repo,
  not a talk), with its GitHub description. Private repos are skipped so their names stay off the site,
  and forks (e.g. `schloerke/leaflet`) are skipped. `HIDE_OTHER` hand-lists repos to leave out (e.g. this site's repo).
  The table is laid out like the packages table: GitHub icon, then the repo name as `<code>` with its description
  in small text after it, then the PRs count. `group` comes from `OTHER_GROUP` (top of the script; unlisted
  repos are "Community"), and buttons above the table filter by it, like the packages language filter.
- `contributions/last.json` and `contributions/<year>.json`: GitHub GraphQL contribution calendars
  (needs a token), the rolling last year plus each year since `SINCE` (one `from`/`to` query each).
  Years before last year keep their committed file and aren't refetched; delete a file to refetch it.
  Commit contributions to `BOT_COMMITS` (rstudio/shinycoreci) are subtracted per day: its nightly
  `build-results.yml` commits to `gh-pages` as `GITHUB_ACTOR` (the last person to edit the cron, i.e. me),
  which added 1 to every weekday. `commitContributionsByRepository` gives per-day counts; the calendar can't
  filter by repo. `gh-pages` history there is trimmed, so matching commit messages doesn't work for old years.
  The page shows the last year, scaled to itself. Its "(since 2018)" link opens a `<dialog>` that
  loads every year and stacks them, sharing one color scale so years compare. The shared `#tip` moves
  into the dialog while it's open, since a modal dialog sits in the top layer above any z-index.
- `talks.json`: `schloerke/presentation-*` and `workshop-*` repos. The date comes from the repo
  name. The title is the repo description, then the README's first `# ` heading (via the `/readme` API, so
  `Readme.md` counts too), then the name slug. `repo` is the repo's full name; `url` is the repo homepage (`http://` upgraded
  to `https://`), or null if it is unset or on github.com. The talks section is a table: icons, title, venue, date.
  The title is plain text; the icons are GitHub (octocat, the repo), a globe for `url` ("Slides" on schloerke.com or slides.com,
  else "Website"), and a film icon for `video` (its length and views in the tooltip), in fixed slots so they line up. Markdown and HTML are stripped out. `TALKS` (top of the script) hand-writes the entries for a repo
  whose name has no date (e.g. `workshop-rinpharma24-shinylive`), that holds several talks (shinydevseries
  → 3 episodes, 2016_03-trelliscope → 3 Tessera talks), or whose repo has no real title (the pre-2019 talks;
  titles and venues come from the LaTeX CV in schloerke/curriculum_vitae). `TALKS_NO_REPO` (top of the script) hand-writes talks from the
  LaTeX CV that have no repo; they get `repo: null` and an empty GitHub icon slot. Their slides, if any, live in `talks/` (compressed with
  Ghostscript `-dPDFSETTINGS=/ebook` first, to keep the repo small; helpr went from 12.4 MB to 0.9 MB). The CV links a talk's `url`, else its repo, else shows plain text. `venue` comes from `VENUES` (top of the script): regexes run against the talk repo name or
  the raw video title, with `{y}` filled in from the year (e.g. `posit-conf` → `posit::conf(2026)`). A `TALKS` entry
  can set `venue` itself. A venue at the start or end of a title (`rstudio::conf(2022) - ...`) is removed from the title.
  The page shows it in the talks table's Venue column, and before the title as `venue · title` in video rows and the timeline tooltip.
  `VENUE_URL` (top of the script) hand-maps a venue to its home page; that row gets a `venue_url` and the venue name becomes a link. `TALK_VIDEO` (top of the script) hand-maps a talk repo to
  its opensource.posit.co recording, because the video's date and title rarely match the talk's. That video
  moves out of `videos.json` and into the talk's `video` field. A `TALK_VIDEO` value can instead be a YouTube URL, for a
  recording not on opensource.posit.co (e.g. Harvard R User Group), or a list of them, one per `TALKS` entry of that repo
  (shinydevseries → 3 episodes), or a hand-written video dict for one hosted elsewhere (the Fields Institute archive), whose
  `minutes` / `views` can be null and whose `note` goes in the tooltip. A comment under `TALK_VIDEO` lists the talks
  known to have no public recording, so nobody goes looking again. Its date, title, length, and views are scraped from the
  watch page's embedded JSON (no API key). GitHub's runners often get a bot-check page or a 429 (rate limit) instead, so then the committed
  `talks.json` video is kept (with a warning). The page shows it as the talk row's film icon (Lucide, ISC),
  and the Videos summary count still includes it.
  Videos and blog posts are tables laid out like the talks table (class `dated`, shared `venueCell` / `dateCell`):
  videos have a film icon (length and views in the tooltip), title, venue, and date; posts have a pen icon, title, and date.
  The talks and videos tables show 6 rows, posts 12, with a "Show all" / "Show fewer" button (`showAll()`).
  Timeline dots within 2% of the axis width of the previous one stack up a row (greedy, at most ~3 rows) so none overlap.
  A timeline dot links to its row (`#talk-<i>`), opens the list if that row is hidden, and highlights the row for 5s.
- `videos.json` / `posts.json`: pages on opensource.posit.co that credit `FULL_NAME` in their front matter
  `people:` list (Shiny Team posts list their contributors there since posit-dev/open-source-website#417).
  The site repo is 2 GB, so the script does a shallow, blobless, sparse `git clone` that fetches only
  `content/blog/**/index.{md,markdown,html}` and `content/resources/videos/*/_index.md` (a few seconds).
  Titles, dates, durations, and YouTube view counts come from the site's `blog/item-index.json` and
  `resources/videos/item-index.json`, joined by permalink. Blog permalinks are rebuilt with the site's
  `hugo.toml` rule `/blog/<date>_<slug or dir>/`, lowercased. Credit comes from the source files, not the site's JSON. Links go to the opensource.posit.co page, not YouTube.
  Video titles have the speaker name and channel ("| RStudio", "| Posit") removed.
  A post's `image` is its feature image from `item-index.json` (or null). Hovering (or focusing) a post row shows it in
  the left margin beside the date, CSS only, when the viewport is wide enough (≥ 72rem) and has hover.
  The `<img>` is `loading="lazy"` and `display: none` until then, so it downloads only on first hover.

Before writing, the script compares row counts (packages per language, `other`, `talks`, `videos`,
`posts`) against the committed `data/` and exits with an error if any drops by more than half.
A source that is down (a 404 reads as "not published") then turns the nightly run red instead of
committing a gap. The page's "Data updated" date shows how stale the data is. If a big drop is real
(e.g. after adding to `HIDE`), delete that file in `data/` and rerun its section (e.g. `make data-packages`).

cranlogs and pypistats don't send CORS headers, which is why the data is fetched at build time
rather than in the browser. `main` has a repository ruleset ("main: CV builds") that requires `cv.yml`'s `build`
check, and the repo allows auto-merge. Its one bypass is a deploy key: `data.yml` checks out with the
`DATA_DEPLOY_KEY` secret (a write deploy key) so its direct pushes to `main` get through; a personal repo's ruleset
can't list the GitHub Actions app as a bypass. `.github/workflows/data.yml` runs `make data` nightly and commits
`data/` and `index.html` (and, on Mondays, `cv/cv_barret_schloerke.pdf` and `parents/places.json`). Its `keepalive` job re-enables the workflow via the API each run, because GitHub
disables scheduled workflows after 60 days without non-bot activity. The job fails after a
hard-coded date on purpose; bump it yearly.

## Commands

```sh
make data                         # rebuild all of data/ (uses `gh auth token` if GITHUB_TOKEN is unset)
make data-packages                # rebuild one section; also data-prs, data-other, data-talks, data-contributions
make data ONLY="packages other"   # rebuild several sections in one run
make html                         # rewrite index.html's static table rows from data/ and cv/cv.json
make cv                           # build cv/cv_barret_schloerke.pdf and cv/resume_barret_schloerke.pdf with typst 0.13.1 (the nightly workflow rebuilds it weekly)
make parents                      # refresh parents/places.json from the Google Maps list
make test                         # unit tests for scripts/build_data.py (scripts/test_*.py)
make serve                        # preview at http://localhost:8000 (override with PORT=...); scripts/serve.py sends Cache-Control: no-store
```

**During development, don't run a full `make data`.** It is slow and its output is long. Rebuild only the
section you changed with its `make data-<section>` target (`talks` also covers `videos` and `posts`). The
sections you skip are read from the committed `data/`. `prs` falls back to the `merged_prs.json` cache.
A partial run keeps the old `summary.updated` date. Leave full runs to the nightly workflow. A new section
needs both an entry in `SECTIONS` (`scripts/build_data.py`) and a `data-<section>` target in the `Makefile`.

In Conductor, `.conductor/settings.toml` defines a `site` run script (`make serve` on
`$CONDUCTOR_PORT`) that starts automatically when a new workspace finishes setup.

## CV (`cv/`)

`cv/index.html` (schloerke.com/cv/) and `cv/cv.typ` (the PDF) render the same data: `cv/cv.json` is
hand-written (contact, summary, experience, education, teaching, awards, publications, earlier research
software, service, skills), and packages, talks, videos, posts, and totals come from `data/`. Packages are
grouped by repo (languages joined, strongest role, every epic tagged with its language when a repo has several);
maintainer / author repos get a full entry with epics as bullets, contributor repos a one-line "Also contributed to".
The page builds plain text in document order so copy/paste reads like the PDF, and prints without its buttons.
Contact info sits top right as a vertical list, each with its icon on the right edge (stacked under the name on
narrow screens); list sections use an icon for a bullet (GitHub / globe, file, talk, film, pen, award, cap, users).
Icons live in `cv/icons.json` (Simple Icons CC0 filled, Lucide ISC outline with `line: true`), shared by the page and
`cv.typ`; most were copied out of `index.html`. The email is stored only as `["user", "domain"]` in `cv.json` and
joined by JS (and Typst), so the address isn't in the HTML or JSON for simple scrapers.
JSON has no comments, so an entry's `not_shown` list (`what`, `url`, `reason`) keeps something we chose to leave off
and why (e.g. a dissertation that thanks Barret only as a friend), so nobody adds it later by mistake; nothing renders it.
A `note` (awards, teaching, service), an experience entry's bullets, or an education entry's notes can have `links: {"words in the text": url}` (e.g. Metamarkets → Druid); `linkify()` in both files splits the
text around each phrase's first match and links it, so a phrase inside an earlier linked one isn't matched twice.
Its "CV (PDF)" and "Resume (PDF)" links open in a new tab. `cv/resume.typ` is the one-page resume
(`cv/resume_barret_schloerke.pdf`): the same data cut down (full bullets for the two current roles, one for the rest except the internship
and any experience entry with `"resume": false` (freelance),
top 8 maintained / authored repos, talk / video / post counts, a few awards; no tagline, no role on package rows,
and only email / website / GitHub / LinkedIn for contacts). It asserts it is one page, so
`make cv` fails if new content pushes it over. `cv/style.typ` holds what both PDFs share (colors, page and text
setup via `#show: style.with(...)`, `row()`, `approx()`, `icon()`, the per-repo `repos` list, and the header).
Colors are the site's light-mode values, copied into `cv/index.html` `:root` and the top of `cv/cv.typ`; keep them in sync.

The PDF is committed. `make cv` builds both PDFs with `--ignore-system-fonts --font-path cv/fonts` (Inter 4.1, OFL, plus
Typst's bundled DejaVu Sans Mono). The nightly workflow rebuilds it weekly (Mondays, UTC) and on any manual run,
with the same Typst version (0.13.1, pinned in `data.yml` and `cv.yml`; bump all three together).
`.github/workflows/cv.yml` runs `make cv` on every PR (no `paths:` filter, since its `build` job is a required check
and a required check that never runs blocks the merge); it commits nothing. The PDF's bytes only change when what it shows changes:
`document(date: none)`, a month rather than a day in the footer, and counts rounded down (`approx()`: PRs to 10s,
totals to 100s, shown as `350+`), so the workflow's `git diff --cached --quiet` commits it only then. Emoji are
stripped in the PDF since the vendored fonts have none. The page shows exact counts.

`job_applications/` is gitignored: it is its own private repo (`schloerke/job_applications`) cloned there, holding
tailored resumes that import `cv/style.typ` and `data/`. Never commit it here: everything in this repo is public on schloerke.com.

## Meals (`meals/`)

`meals/index.html` (schloerke.com/meals/, `noindex`) shows Barret's weekly meals and recipes from the
private `schloerke/dinner-hub` repo, behind a password. dinner-hub's `publish-site.yml` workflow pushes
`data/dinner-hub.enc.json` straight to `main` with a write deploy key (deploy keys bypass the ruleset).
The file is encrypted (PBKDF2-SHA256 key from the password, AES-256-GCM; `{v, iter, salt, iv, data}`, base64),
so the plain data never lands in this public repo. Never commit it unencrypted. The page decrypts with Web Crypto,
then saves the raw key (not the password) in a `dinnerhub` cookie for 30 days (`Path=/meals/`); a key that stops
working (password changed) is cleared. `#<recipe-slug>` shows one recipe. The page copies the colors and theme
button from `index.html`; keep them in sync. Test locally against the committed file with the real password.
Never write a local build of `data/dinner-hub.enc.json`: it holds the real data, and one encrypted with a test
password would publish it if committed. Only dinner-hub's workflow writes that file. Before it exists the page says "No meal data yet."

## Parents (`parents/`)

`parents/index.html` (schloerke.com/parents/, `noindex`, not linked from any page) shows restaurants near Barret
for Barret's parents: a Leaflet 1.9.4 map (unpkg with SRI hashes, OpenStreetMap tiles; full window width less a 2rem gutter, fixed aspect ratio; Leaflet.markercluster 1.5.3 merges pins within 40px into a numbered circle whose hidden text lists the names) and a table (name linking to
Google Maps by `cid`, street, notes, town). Its data, `parents/places.json`, comes from the shared Google Maps list
"Parents dinner" via `scripts/build_parents.py` (`make parents`; the nightly workflow runs it on Mondays, UTC, and on any manual run). Google has no API for
saved lists, so the script reads the Maps web app's `entitylist/getlist` JSON; if that shape changes, the script
exits with an error and keeps the committed file; in the workflow that is only a warning, so the rest of the data still commits. The Notes column shows each place's note from the Google list (e.g. "Steak").
To research notes for new places (cuisine, price, "good for"), use the `restaurant-notes` skill
(`.claude/skills/restaurant-notes/SKILL.md`): notes are pasted into the Google list by hand, then `make parents`.
The page copies the colors and theme button from `index.html`; keep them in sync.

## Hand-edited content

The bio and nav links are hand-written in `index.html`. The nav is all icons in two groups:
GitHub / Bluesky / ORCID (filled, Simple Icons, CC0), then CV (links to `cv/`) / Talks / Blog posts (outline, Lucide, ISC,
styled by `.links .line`). Each icon link has `aria-label` and `title`.

The page also fetches the hand-written `cv/cv.json`, so the CV and the home page share one source:
- `publications` → the Papers table. Papers are low priority, so that section is a `<details>` that starts
  collapsed. It is a `dated` table: the nav's CV (file) icon linking the paper (authors in the tooltip), title,
  journal (the `venue` up to its first number, e.g. "The R Journal"; the full venue is in the tooltip), and year.
- `research` → the "Earlier work" table under Other repos: projects from before PRs were common, so they
  never reach `MIN_PRS`. Icon (GitHub if the `url` is on github.com, else a globe), name with its `about`,
  `org`, and years (from `start` / `end`).
- `projects` → the "Side projects" table after it, and a "Side projects" section in the CV page and PDF (not the resume):
  unpaid favors and hobby work, same fields as `research` but `url` may be null (no icon, plain name) and the
  name is plain text, not `<code>`. Paid side work goes in the "Freelance Developer" experience entry instead.
