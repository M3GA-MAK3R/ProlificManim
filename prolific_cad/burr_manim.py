"""Manim adapter: visualize the burr puzzle from the shared math core.

Render with ManimGL:
    manimgl prolific_cad/burr_manim.py BurrAssembly

Consumes the SAME Box lists as the Blender adapter (burr_math.py), so the
animation and the printed part are guaranteed to describe identical geometry.
This is the "first principles" payoff: derive once, render and fabricate from
the same source.

Requires the shared math package:
    pip install git+https://github.com/M3GA-MAK3R/prolific-cad-math.git
"""

from __future__ import annotations

import math

from manimlib import (  # type: ignore
    Cube,
    Group,
    ThreeDScene,
    Write,
    Text,
    RIGHT,
)

from prolific_cad_math import standard_six_piece_burr


# Assembly transforms mirror burr_blender._ASSEMBLY (units, not mm).
_ASSEMBLY = [
    ((0, 0, 0), (0, 0, 0)),
    ((0, 0, 0), (0, 2, 2)),
    ((0, 0, math.pi / 2), (2, 0, 0)),
    ((0, 0, math.pi / 2), (0, 0, 2)),
    ((0, math.pi / 2, 0), (2, 0, 0)),
    ((0, math.pi / 2, 0), (0, 2, 0)),
]

UNIT = 0.4  # manim scene units per voxel


def _piece_group(piece, unit=UNIT):
    """Build a Manim Group of cubes representing one burr piece."""
    cubes = []
    for b in piece.boxes:
        c, s = b.to_mm(unit_mm=unit, clearance_mm=0.0)
        cube = Cube(side_length=1)
        cube.set_width(s[0], stretch=True)
        cube.set_height(s[1], stretch=True)
        cube.set_depth(s[2], stretch=True)
        cube.move_to([c[0], c[1], c[2]])
        cube.set_color(rgb_to_hex(piece.color))
        cubes.append(cube)
    return Group(*cubes)


def rgb_to_hex(rgb):
    r, g, b = (int(255 * v) for v in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


class BurrAssembly(ThreeDScene):
    """Show the 6 pieces sliding together into the interlocking cross."""

    def construct(self):
        title = Text("6-Piece Burr — derived from voxel math", font_size=28)
        title.to_edge(RIGHT)
        self.play(Write(title))

        pieces = standard_six_piece_burr()
        groups = []
        for idx, p in enumerate(pieces):
            g = _piece_group(p)
            rot, off = _ASSEMBLY[idx]
            g.rotate(rot[2], axis=[0, 0, 1])
            g.rotate(rot[1], axis=[0, 1, 0])
            # start exploded, then move to assembled position
            g.shift([off[0] * UNIT, off[1] * UNIT, off[2] * UNIT])
            g.shift([(idx - 2.5) * 3 * UNIT, 0, 0])  # exploded offset
            groups.append((g, off))
            self.add(g)

        # collapse to assembled cross
        anims = []
        for g, off in groups:
            anims.append(
                g.animate.shift(
                    [-(groups.index((g, off)) - 2.5) * 3 * UNIT, 0, 0]
                )
            )
        self.play(*anims, run_time=3)
        self.wait(2)
