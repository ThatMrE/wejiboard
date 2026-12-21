# Weji

Weji is a laser-cut wooden spirit board that answers in emoji instead of letters. Handmade in Richmond, Virginia, and headed to Kickstarter in late summer 2027.

The site is a static page: the board story, a photo gallery, and a launch-list form that posts to Netlify Forms.

**Live:** [https://wejiboard.com](https://wejiboard.com)

## Local preview

There is no build step and no dependencies. From the repository root:

```bash
python3 -m http.server 8080
```

Then open [http://localhost:8080](http://localhost:8080).

The notify form is marked `data-netlify="true"`. Netlify accepts submissions on the deployed site. A local static server will not store them.

## Deploy

[Netlify](https://www.netlify.com/) publishes this repository as a static site. `netlify.toml` sets the publish directory to the repo root and sends security headers with every response.
