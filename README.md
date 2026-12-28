# Weji

Weji is a laser-cut birch plywood spirit board with a hand-finished dark walnut planchette. It answers in emoji instead of letters. Handmade in Richmond, Virginia.

The Kickstarter runs August 10 – September 2, 2027. Shipping is US-only. Boards ship September 27 – October 15, 2027, before Halloween, and custom boards ship in November 2027.

The site is a static page: the board story, a photo gallery, and a launch-list form that posts to Netlify Forms.

**Live:** [https://wejiboard.com](https://wejiboard.com)

## Local preview

There is no build step and no site dependencies. From the repository root:

```bash
python3 -m http.server 8080
```

The Claude skills under `.claude/skills/` are stdlib-only Python. They are checked on
Python 3.14.11 and 3.15.3 (`requires-python` is 3.10+).

Then open [http://localhost:8080](http://localhost:8080).

The notify form is marked `data-netlify="true"`. Netlify accepts submissions on the deployed site. A local static server will not store them.

## Deploy

[Netlify](https://www.netlify.com/) publishes this repository as a static site. `netlify.toml` sets the publish directory to the repo root and sends security headers with every response.
