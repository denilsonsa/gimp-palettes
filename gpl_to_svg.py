#!/usr/bin/env python3

import argparse
import glob
import os.path
from math import ceil
from textwrap import dedent
from xml.sax.saxutils import escape

from gpl_to_html import GimpPalette


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PALETTES_DIR = os.path.join(SCRIPT_DIR, 'palettes')


def find_palette_file(name):
    '''Resolves a palette name/path passed on the command line into an
    existing *.gpl file path.

    Accepts a full (or relative) path to a *.gpl file, the same path
    without the .gpl extension, or just the base name of a file inside the
    palettes/ directory (with or without the .gpl extension).
    '''
    candidates = [name] if name.endswith('.gpl') else [name, name + '.gpl']

    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate

    for candidate in candidates:
        path = os.path.join(DEFAULT_PALETTES_DIR, os.path.basename(candidate))
        if os.path.isfile(path):
            return path

    raise FileNotFoundError(
        'Could not find a *.gpl file matching {0!r}'.format(name))


def parse_args():
    parser = argparse.ArgumentParser(
        description='Generates an SVG image from GIMP palettes',
        epilog='This script reads one or more *.gpl files and creates one'
        ' SVG image for each of them, with every color rendered as a'
        ' square sample. If no palette is given, every *.gpl file inside'
        ' the palettes/ directory is converted. A palette may be given as'
        ' a path to a *.gpl file, or just by its name (with or without the'
        ' .gpl extension), in which case it is looked up in the palettes/'
        ' directory.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        '-s', '--size',
        type=int,
        default=50,
        help='Width and height (in pixels) of each color sample'
    )
    parser.add_argument(
        '-d', '--output-dir',
        default='.',
        help='Directory where the *.svg files will be written'
    )
    parser.add_argument(
        'palettes',
        nargs='*',
        help='GIMP Palette files (*.gpl), or palette names to be looked up'
        ' in the palettes/ directory'
    )
    return parser.parse_args()


def palette_to_svg(pal, cell_size=50):
    cols = pal.columns or 16
    rows = ceil(len(pal.colors) / cols)
    width = cols * cell_size
    height = rows * cell_size

    rects = []
    for i, color in enumerate(pal.colors):
        x = (i % cols) * cell_size
        y = (i // cols) * cell_size
        title = '{0}\n{1}\n{2}, {3}, {4}'.format(
            color.name, color.pRRGGBB, color.r, color.g, color.b)
        rects.append(dedent('''\
            <rect x="{x}" y="{y}" width="{size}" height="{size}" fill="{fill}"><title>{title}</title></rect>\
        ''').format(
            x=x,
            y=y,
            size=cell_size,
            fill=color.prrggbb,
            title=escape(title),
        ))

    return dedent('''\
        <?xml version="1.0" encoding="UTF-8"?>
        <svg xmlns="http://www.w3.org/2000/svg" version="1.1"
             width="{width}" height="{height}" viewBox="0 0 {width} {height}"
             shape-rendering="crispEdges">
        <title>{name}</title>
        {rects}
        </svg>
    ''').format(
        width=width,
        height=height,
        name=escape(pal.name),
        rects='\n'.join(rects),
    )


def main():
    options = parse_args()

    if options.palettes:
        filenames = [find_palette_file(name) for name in options.palettes]
    else:
        filenames = sorted(glob.glob(os.path.join(DEFAULT_PALETTES_DIR, '*.gpl')))

    if options.output_dir != '.':
        os.makedirs(options.output_dir, exist_ok=True)

    for filename in filenames:
        pal = GimpPalette.new_from_filename(filename)
        svg = palette_to_svg(pal, cell_size=options.size)

        basename = os.path.splitext(os.path.basename(filename))[0]
        out_path = os.path.join(options.output_dir, basename + '.svg')
        with open(out_path, 'w') as f:
            f.write(svg)
        print('Wrote {0}'.format(out_path))


if __name__ == '__main__':
    main()
