"""How a part comes out of its place, and the room it needs on the way.

A part is described where it sits in the case. Its removal is the way out from there, move by move:

    removal = [Slide((0, -3, 0)), Slide((0, 0, 10))]   # slide back 3 mm, then lift 10 mm
    room = swept(board.keepout(), removal)            # the keepout at every point of the way

Each move starts where the last one ended; the room is the union of their sweeps (solidsweep,
through the cache). The way in is the same way backwards, so it needs the same room.
A slide and a turn at the same time isn't possible (solidsweep 0.1.0): make it a chain of moves.

Slides in a row are one sweep along a polyline: solidsweep joins the legs and checks the result.
Swept one by one, each leg's result is only as exact as solidsweep's tolerance (1e-4): the T420's
adapter board printed on its rear came out of the slide back with vertices 8e-6 off, and the exact
fuse with the lift made edges of 1e-5 and an invalid room (Dec 9).
"""

from dataclasses import dataclass
from itertools import accumulate

from build123d import Axis, Part, Polyline, Pos, Shape, Vector

from rethink_case import cache


@dataclass(frozen=True)
class Slide:
    vector: tuple[float, float, float]


@dataclass(frozen=True)
class Turn:
    axis: Axis
    angle: float  # degrees, right-handed about the axis' direction


Move = Slide | Turn


def swept(body: Shape, removal: list[Move]) -> Part:
    """Everything `body` passes through on its way out. No moves: the body itself."""
    pieces, current = [], body
    for leg in _legs(removal):
        if isinstance(leg, Turn):
            pieces.append(cache.solid_revolve(current, leg.axis, leg.angle))
            current = current.rotate(leg.axis, leg.angle)
        else:  # slides in a row: one vector, or a polyline through where each one ends
            ends = list(accumulate((Vector(*s.vector) for s in leg), initial=Vector(0, 0, 0)))
            path = leg[0].vector if len(leg) == 1 else Polyline(*ends)
            pieces.append(cache.solid_sweep(current, path))
            current = Pos(ends[-1]) * current
    if not pieces:
        return Part(body.wrapped)
    room = pieces[0] + pieces[1:] if len(pieces) > 1 else pieces[0]
    return Part(room.clean().wrapped)


def _legs(removal: list[Move]) -> list[Turn | list[Slide]]:
    """The moves, with the slides in a row together."""
    legs = []
    for move in removal:
        if isinstance(move, Slide) and legs and isinstance(legs[-1], list):
            legs[-1].append(move)
        else:
            legs.append([move] if isinstance(move, Slide) else move)
    return legs
