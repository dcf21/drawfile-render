# test_path_caps.py
#
# Regression tests for the cap fields in a Draw path style word.
#
# Copyright (C) 2026-2027 zhyunran and Dominic Ford
#
# This code is free software; you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free Software
# Foundation; either version 3 of the License, or (at your option) any later
# version.
#
# You should have received a copy of the GNU General Public License along with
# this file; if not, write to the Free Software Foundation, Inc., 51 Franklin
# Street, Fifth Floor, Boston, MA  02110-1301, USA

# ----------------------------------------------------------------------------

"""Regression tests for the cap fields in a Draw path style word."""

import struct
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from graphics_context import GraphicsContext, GraphicsPage
from render_drawfile import DrawFileRender


class PathCapTests(unittest.TestCase):
    def render_path(self, style, commands):
        # At 180 dpi, 256 Draw units are one pixel. Leave room for both arrows.
        bbox = (0, 0, 160 * 256, 100 * 256)
        header = struct.pack("<4sII12s4i", b"Draw", 201, 0, b"Test", *bbox)
        path = struct.pack("<{}i".format(len(commands)), *commands)
        obj = struct.pack("<II4i4I", 2, 40 + len(path), *bbox, 0xffffffff, 0, 8 * 256, style)
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "test.draw"
            filename.write_bytes(header + obj + path)
            drawing = DrawFileRender(str(filename))
            drawing.render_to_context(str(filename), "png", dots_per_inch=180)
            with Image.open(str(filename) + ".png") as image:
                alpha = image.convert("RGBA").getchannel("A")

        def opacity(x, y):
            scale = 180 / 0.0254
            return alpha.getpixel((int(drawing.x_pos(x * 256) * scale), int(drawing.y_pos(y * 256) * scale)))

        return opacity

    def test_triangle_direction(self):
        line = [2, 48 * 256, 50 * 256, 8, 112 * 256, 50 * 256, 0]
        # Triangle half-width 2 and length 3, in units of the stroke width.
        for flags, left, right in [(0x0c, 0, 255), (0x30, 255, 0), (0x3c, 255, 255)]:
            with self.subTest(flags=flags):
                opacity = self.render_path(0x30200000 | flags, line)
                self.assertEqual(opacity(32, 50), left)
                self.assertEqual(opacity(128, 50), right)
                self.assertEqual(opacity(138, 50), 0)

    def test_round_start_and_square_end(self):
        line = [2, 48 * 256, 50 * 256, 8, 112 * 256, 50 * 256, 0]
        opacity = self.render_path(0x18, line)
        self.assertEqual(opacity(46, 50), 255)
        self.assertEqual(opacity(44, 53), 0)
        self.assertEqual(opacity(114, 52), 255)

    def test_curve_uses_end_tangent(self):
        curve = [2, 48 * 256, 50 * 256, 6, 48 * 256, 70 * 256,
                 112 * 256, 70 * 256, 112 * 256, 50 * 256, 0]
        opacity = self.render_path(0x3020000c, curve)
        self.assertEqual(opacity(112, 34), 255)
        self.assertEqual(opacity(132, 50), 0)

    def test_closed_path_has_no_arrow(self):
        path = [2, 48 * 256, 50 * 256, 8, 112 * 256, 50 * 256, 8, 112 * 256, 80 * 256, 5, 0]
        opacity = self.render_path(0x3020003c, path)
        self.assertEqual(opacity(32, 50), 0)
        self.assertEqual(opacity(112, 94), 0)

    def test_arrows_do_not_fill_path(self):
        # An unfilled closed triangle, followed by an open line with arrows
        path = [2, 20 * 256, 20 * 256, 8, 60 * 256, 20 * 256, 8, 60 * 256, 80 * 256, 5,
                2, 100 * 256, 50 * 256, 8, 120 * 256, 50 * 256, 0]
        opacity = self.render_path(0x3020003c, path)
        self.assertEqual(opacity(50, 35), 0)
        self.assertEqual(opacity(60, 50), 255)
        self.assertEqual(opacity(136, 50), 255)

    def test_no_gap_between_line_and_cap(self):
        # On a diagonal line, antialiasing can leave a gap where each cap meets the line
        line = [2, 48 * 256, 30 * 256, 8, 107 * 256, 71 * 256, 0]
        for style in (0x3020003c, 0x18, 0x24):
            opacity = self.render_path(style, line)
            for x, y in ((48, 30), (107, 71)):
                for step in range(-8, 9):
                    with self.subTest(style=hex(style), x=x, step=step):
                        self.assertGreater(opacity(x + 0.82 * step / 4, y + 0.57 * step / 4), 250)

    def test_stroke_preserves_path(self):
        with tempfile.TemporaryDirectory() as directory:
            with GraphicsPage(img_format="png", output=str(Path(directory) / "test"), width=0.1, height=0.1) as page:
                context = GraphicsContext(page=page)
                for caps in ((0, 0), (1, 2), (3, 3)):
                    with self.subTest(caps=caps):
                        context.begin_path()
                        context.move_to(x=0.02, y=0.02)
                        context.line_to(x=0.08, y=0.06)
                        before = list(context.context.copy_path())
                        context.stroke(start_cap=caps[0], end_cap=caps[1], triangle_width=1, triangle_length=2)
                        self.assertEqual(list(context.context.copy_path()), before)
