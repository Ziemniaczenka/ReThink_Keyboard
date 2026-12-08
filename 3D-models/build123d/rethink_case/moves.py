"""How a part comes out of its place, and the room it needs on the way.

A part is described where it sits in the case. Its removal is the way out from there, move by move:

    removal = [Slide((0, -3, 0)), Slide((0, 0, 10))]   # slide back 3 mm, then lift 10 mm
    room = swept(board.keepout(), removal)            # the keepout at every point of the way

Each move starts where the last one ended; the room is the union of their sweeps (solidsweep,
through the cache). The way in is the same way backwards, so it needs the same room.
A slide and a turn at the same time isn't possible (solidsweep 0.1.0): make it a chain of moves.
"""

from dataclasses import dataclass

from build123d import Axis, Part, Pos, Shape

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
    for move in removal:
        if isinstance(move, Slide):
            pieces.append(cache.solid_sweep(current, move.vector))
            current = Pos(*move.vector) * current
        else:
            pieces.append(cache.solid_revolve(current, move.axis, move.angle))
            current = current.rotate(move.axis, move.angle)
    if not pieces:
        return Part(body.wrapped)
    room = pieces[0] + pieces[1:] if len(pieces) > 1 else pieces[0]
    return Part(room.clean().wrapped)
