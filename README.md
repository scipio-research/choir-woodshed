# choir-woodshed

Practice pages for choir singers: pick your part, hear it, sing it, and get your notes and rhythm marked.

## Songs

- **A cappella**: Go Tell It On The Mountain
- **Handel · Messiah**: the choruses Nos. 4, 7, 9, 12, 17, 21, 44 and 53 (No. 53 as two pages, "Worthy Is the Lamb" and "Amen")

## Build

    python3 src/build.py

This writes the whole site into `site/`: a home page (`index.html`) and one page per song. Every page is a single
self-contained file, so the folder works opened straight from disk, offline, or uploaded to any web host.
Keep the pages together in one folder, because the home page and the song menu link between them.
Python 3 is all it needs.

`python3 src/build.py --out DIR` writes somewhere else.

## Publishing

The site is hosted on AWS Amplify. `amplify.yml` tells Amplify to run the build above on every push and to publish
`site/`, which is why `site/` itself is not kept in the repository. Publish that folder and nothing else: the
home page must be the `index.html` at the top of what is published, with the song pages beside it.

## Sources

Edit these, then build. Do not edit the built pages.

| File | What it is |
|---|---|
| `src/engine.html` | The practice page, shared by every song |
| `src/home.html` | The home page |
| `src/catalog.json` | The sets of songs, in the order shown, with each set's credit line |
| `src/songs/<set>/*.json` | The music, one file per song (format described at the top of `src/build.py`) |
| `src/logo.png` | The logo |
| `src/moved.html` | A forwarding page for an address a practice page used to have (the root `Go-Tell-It-Practice.html` is one) |

To add a song, put its file into the folder of its set (or add a set to `catalog.json` and a folder of the same
name) and build. The build stops if a bar in any part is not as long as the song says.

## Credits and limits

- The Messiah notes and words are adapted from the MuseScore rehearsal files by
  [Café Puccini](https://cafe-puccini.dk/index.php/georg-friedrich-handel/), licensed
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), and corrected against the Novello vocal
  score. Those song files and the pages built from them are shared under the same licence, for non-commercial use,
  and the credit stays on the pages.
- No recordings and no scanned scores belong in this repository. For Go Tell It, each singer can load their own
  copy of the recording to sing along with; it stays on their device.
