# Scripts

This project includes a few developer scripts. If you only want to consume
the palettes, you can ignore this document. If you want to contribute to the
repository, these scripts can be useful. Some may need to be adapted to your
environment.

All Python scripts require Python 3. Shell scripts use `/bin/sh` (or `bash`,
where noted) and are expected to be run from the root of this repository.

## `gpl_to_html.py`

Generates a single HTML page previewing one or more GIMP palettes, with
mouse-over/click info, a search box, and a "border" toggle. This is the
script that generates the [online preview page][preview].

```
usage: gpl_to_html.py [-h] [-t] [-o OUTPUT] [palettes ...]

positional arguments:
  palettes              GIMP Palette files (*.gpl)

options:
  -h, --help            show this help message and exit
  -t, --test            Run the self-test (doctest) of this script
  -o OUTPUT, --output OUTPUT
                        Output HTML file (default: -, i.e. stdout)
```

Examples:

```sh
# Preview every palette in the palettes/ directory.
./gpl_to_html.py -o preview.html palettes/*.gpl

# Preview a single palette, printed to stdout.
./gpl_to_html.py palettes/Windows-MFC-hexagonal.gpl
```

[preview]: https://denilsonsa.github.io/gimp-palettes/

## `gpl_to_svg.py`

Generates one standalone SVG image per GIMP palette, with each color
rendered as a square sample (50px by default). Useful for embedding a
palette preview as an image (e.g. in a README) instead of an interactive
HTML page.

```
usage: gpl_to_svg.py [-h] [-s SIZE] [-d OUTPUT_DIR] [palettes ...]

positional arguments:
  palettes              GIMP Palette files (*.gpl), or palette names to be
                        looked up in the palettes/ directory

options:
  -h, --help            show this help message and exit
  -s SIZE, --size SIZE  Width and height (in pixels) of each color sample
                        (default: 50)
  -d OUTPUT_DIR, --output-dir OUTPUT_DIR
                        Directory where the *.svg files will be written
                        (default: .)
```

A palette may be given as a path to a `.gpl` file, or just by its name (with
or without the `.gpl` extension), in which case it is looked up in the
`palettes/` directory. If no palette is given, every `*.gpl` file inside
`palettes/` is converted. Each output file is named after the palette's
file, e.g. `Windows-MFC-hexagonal.gpl` produces `Windows-MFC-hexagonal.svg`.

Examples:

```sh
# Generate Windows-MFC-hexagonal.svg in the current directory.
./gpl_to_svg.py Windows-MFC-hexagonal

# Same, but with 20px samples, and using the explicit file path.
./gpl_to_svg.py -s 20 palettes/Windows-MFC-hexagonal.gpl

# Convert every palette into svg/*.svg.
./gpl_to_svg.py -d svg
```

## `sort_by_hue.py`

Reads a GPL palette from stdin and writes it back to stdout with the colors
sorted: grayscale colors first, then chromatic colors sorted by hue and
lightness. Lines that aren't a color (header, `Name:`, `Columns:`, comments)
are passed through unchanged, in their original position.

```sh
./sort_by_hue.py < palettes/SomePalette.gpl > sorted.gpl
```

Note: since comment/header lines are only passed through in-place (not
reordered with the colors), this works best on palettes where all the color
lines are contiguous.

## `hex_to_decimal_rgb.py`

Reads text from stdin and replaces every `#fff`/`#ffffff`-style hex color
with its `r g b` decimal equivalent (space-separated, matching the GPL
color format). Useful for converting a list of hex colors (e.g. copied from
a webpage) into the color lines of a new `.gpl` file.

```sh
echo '#fff #FF00aa' | ./hex_to_decimal_rgb.py
#   -> 255 255 255  255   0 170
```

## `colorbrewer_converter.ipynb`

A Jupyter notebook that converts `colorbrewer_schemes.json` (a manually
reformatted copy of ColorBrewer's [`colorbrewer_schemes.js`][cb-js]) into
GIMP palette files under `palettes/`, one file per ColorBrewer palette
(all of that palette's color-count variants stacked as rows). Only needs
to be re-run if `colorbrewer_schemes.json` is updated.

[cb-js]: https://github.com/axismaps/colorbrewer/blob/master/colorbrewer_schemes.js

## `make_index_html.sh`

Wraps `gpl_to_html.py` to build the actual `index.html` published on the
`gh-pages` branch: it converts every palette in `palettes/`, rewrites
relative palette links into absolute `raw.githubusercontent.com` links (so
the page works when copied outside the repo), adds analytics, and adds a
page title/header.

```sh
./make_index_html.sh index.html
```

## `html-of-all-palettes-on-my-system.sh`

A convenience script (meant to be edited to match your own machine) that
runs `gpl_to_html.py` over this repository's `palettes/` directory plus a
number of hardcoded local paths where GIMP, Aseprite, Inkscape, MyPaint,
etc. store their own palettes — producing a single `all-palettes.html` with
everything installed on your system. Not used in CI; it's a personal
utility for previewing palettes actually installed locally.

```sh
./html-of-all-palettes-on-my-system.sh
```

## `update_gh-pages_branch.sh`

Publishes a new `index.html` to the `gh-pages` branch:

1. Runs `make_index_html.sh` to build `index_new.html`.
2. Checks out `gh-pages`, replaces `index.html` with the new one, and
   commits if it changed.
3. Checks out `master` again.
4. Makes every file in `palettes/*.gpl` read-only, to help prevent GIMP
   from silently stripping their comments if opened by accident.

It does **not** push anything; the final line reminds you to run
`git push --all` yourself. In practice this is normally handled by the
[`gh-pages.yml`](.github/workflows/gh-pages.yml) GitHub Actions workflow
instead of being run manually.

```sh
./update_gh-pages_branch.sh
```
