# Phoenix Fire Labs website

The website for Phoenix Fire Labs and Mockingbird: static pages on Vercel, behind a password gate.

## Files

- `index.html`: the site, one page with its CSS and JavaScript inline
- `login.html`: the password gate every visitor sees first
- `api/login.js`: Edge function that checks the password and sets a signed session cookie
- `middleware.js`: Edge middleware that sends visitors without a valid session to `login.html`
- `assets/`: photographs, the map, the light logo and the demo call audio; sources and credits are in `assets/credits.json`
- `og-image.jpg`, `twitter-image.jpg`, `favicon.ico`, `apple-touch-icon.png`: link preview card and icons

## Password gate

Set two environment variables in Vercel:

- `SITE_PASSWORD`: the password visitors enter
- `SESSION_SECRET`: a long random string that signs the session cookie

Sessions last 30 days. Images, fonts, styles, scripts, `login.html` and `/api/login` are served without a session so the gate can render.

## Preview locally

```sh
python3 -m http.server 8000
```

Then open http://localhost:8000/index.html. A plain static server shows the pages without the gate, which only runs on Vercel.

## Content to confirm before launch

The request board and the ICS forms on the page use Mockingbird's synthetic scripted scenario. Dates, frequencies and operational periods on the forms are samples and are stamped as such.
