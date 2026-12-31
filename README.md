# Lexiglance Website

[![CI](https://github.com/MattFor/lexiglance.mattfor.com/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/MattFor/lexiglance.mattfor.com/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![|](https://img.shields.io/badge/-6e7681?style=flat)
[![Discord](https://img.shields.io/badge/Discord-5865F2?logo=discord&logoColor=white)](https://discord.gg/T2yNra8A9x)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/mattfor)

The website of Lexiglance, a free system-wide popup dictionary for Windows, Linux and macOS.

![Four views of lexiglance.mattfor.com in the dark theme: the pointer stops on words in seven languages and their popups appear, a recording in a film, the flashcard section, and the anti-cheat page](docs/images/showcase.gif)

## Features

- A text in each of seven languages: point at a word to see the real popup of the program, with the offline translation of the sentence
- Unedited recordings of the program over a film, a game and a web page
- Pages about anti-cheat systems, privacy and a safe download
- Dark and light. No cookie, no tracker, no request to another host
- Open to every search engine, AI crawler and archive: `robots.txt`, `sitemap.xml`, `llms.txt` and JSON-LD

## Requirements

- Python 3.10 or later to build the HTML pages and sitemap.
- Node.js 24 or later to run the site test suite and Prettier.
- Ruff to lint and format `src/build.py`.

## Building

Clone the repository and rebuild the pages into `site/`:

```sh
git clone https://github.com/MattFor/lexiglance.mattfor.com.git
cd lexiglance.mattfor.com
python3 src/build.py
```

Serve `site/` locally to view the pages in a browser:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 -d site
```

The link preview `site/img/share.gif` is a recording of `share/index.html`.

Run the site checks, Prettier and Ruff:

```sh
node --test test/site.test.mjs
npx --yes prettier@3.9.6 --check .
ruff check .
ruff format --check .
```

## License

MIT, see [LICENSE](LICENSE). By [MattFor](https://github.com/MattFor).

Subset fonts in `site/font/` keep the [SIL Open Font License 1.1](site/font/LICENSE.txt); recordings and definitions carry CC BY 3.0, GPL 2.0 and CC BY-SA 4.0 credits in each page footer.
