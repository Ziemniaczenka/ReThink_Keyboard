"""The assembly as a movie in the viewer (ocp_vscode's Animation): the parts go in one step after another, each
along its own way in (user, Dec 11).

    Piece   a part: its shapes in K (where it rests) with their colours, the point it turns about (pivot) and the
            axis through it ("x", "y" or "z")
    Pose    where a piece is on its way: turned `angle` degrees (right-handed) about its axis through its pivot,
            then moved by `at`; Pose() is where it rests
    Movie   the pieces that stand still (the case) and the steps. In a step some pieces go from pose to pose
            together, each leg `leg` seconds. A piece shows up at its first pose when its first step starts
            (until then it waits far away), and stays at its last pose until it moves again
    way_in  the poses along a way in: a bay's way out (slides) backwards, from `above` over where it ends

The viewer turns an object about its own origin: each piece is a group placed at its pivot, its shapes inside
placed back from it, so its turns are about the pivot. A track's moves add to where the group is. The viewer's
animation (three.js) reads `[ ] . : /` in a name as part of the path, so a track for "control board: bar" found no
object (user, Dec 11: the bars stood still): in the viewer the pieces are named without them (`node`).
"""

import re
from dataclasses import dataclass

from build123d import Color, Compound, Pos, Shape, Vector

AWAY = (0.0, 0.0, 2000.0)  # where a piece waits before its first step: out of sight


def node(name: str) -> str:
    """A piece's name in the viewer: "control board: bar" -> "control board - bar" (see the module docstring)."""
    return re.sub(r"[\[\].:/]", "_", name.replace(": ", " - "))


@dataclass(frozen=True)
class Pose:
    at: tuple[float, float, float] = (0.0, 0.0, 0.0)
    angle: float = 0.0


@dataclass(frozen=True)
class Piece:
    name: str
    shapes: tuple[tuple[Shape, str, float], ...]  # (shape in K, colour, alpha)
    pivot: tuple[float, float, float] = (0.0, 0.0, 0.0)
    axis: str = "z"


def piece(name: str, shape: Shape, color: str, alpha: float = 1.0, pivot=(0.0, 0.0, 0.0), axis: str = "z", extra=()) -> Piece:
    """A Piece of one shape (and `extra` (shape, colour, alpha) that go with it: a panel's windows)."""
    return Piece(name, ((shape, color, alpha), *extra), tuple(pivot), axis)


def way_in(removal, above: float = 20.0) -> list[Pose]:
    """The poses along a way in: the way out backwards, starting `above` over where it ends. A turn (about X)
    turns the piece about its pivot: give it the turn's axis there (less the slides before it)."""
    at, angle, poses = Vector(0, 0, 0), 0.0, [Pose()]
    for m in removal:
        if hasattr(m, "vector"):
            at = at + Vector(*m.vector)
        else:
            angle += m.angle * m.axis.direction.X
        poses.append(Pose(tuple(at), angle))
    return [Pose(tuple(at + Vector(0, 0, above)), angle), *reversed(poses)]


class Movie:
    """The pieces and the steps (see the module docstring); `show()` puts it into the viewer and plays it."""

    def __init__(self, name: str, still: tuple[Piece, ...] = ()):
        self.name, self.still = name, still
        self.pieces: dict[str, Piece] = {}
        self.keys: dict[str, list[tuple[float, Pose | None]]] = {}  # None: away
        self.steps: list[tuple[float, str]] = []
        self.moves: list[dict[str, list[Pose]]] = []  # each step's, for the pictures (guide.py)
        self.time = 0.0

    def add(self, *pieces: Piece) -> None:
        for p in pieces:
            if p.name in self.pieces or any(s.name == p.name for s in self.still):
                raise ValueError(f"two pieces called {p.name!r}")
            self.pieces[p.name], self.keys[p.name] = p, [(0.0, None)]

    def step(self, title: str, moves: dict[str, list[Pose]], leg: float = 1.0, pause: float = 0.4) -> None:
        """The pieces in `moves` go through their poses together, in as many legs as the longest has."""
        start = self.time
        legs = max(len(poses) - 1 for poses in moves.values())
        span = max(legs, 1) * leg
        for name, poses in moves.items():
            keys = self.keys[name]
            if keys[-1][1] is None:  # its first step: from away to its first pose at once
                if start > 0:
                    keys.append((start - 0.001, None))
                else:
                    keys.clear()
            keys.append((start, poses[0]))
            for k, pose in enumerate(poses[1:], 1):
                keys.append((start + span * k / (len(poses) - 1), pose))
        self.steps.append((start, title))
        self.moves.append(moves)
        self.time = start + span + pause

    def compound(self) -> Compound:
        """The pieces where they rest, each a group at its pivot, the still ones too."""
        groups = []
        for p in (*self.still, *self.pieces.values()):
            children = []
            for k, (shape, color, alpha) in enumerate(p.shapes):
                child = Pos(*(-v for v in p.pivot)) * shape
                child.label, child.color = (node(p.name) if k == 0 else f"{node(p.name)} ({k})"), Color(color, alpha)
                children.append(child)
            group = Compound(children=children, label=node(p.name))
            group.location = Pos(*p.pivot)
            groups.append(group)
        return Compound(children=groups, label=node(self.name))

    def tracks(self) -> list[tuple[str, str, list[float], list]]:
        """(path, action, times, values) for the viewer: "t" moves (from where it rests), "rx"/"ry"/"rz" turns."""
        found = []
        for name, keys in self.keys.items():
            path = f"/{node(self.name)}/{node(name)}"
            times = [round(t, 3) for t, _ in keys]
            found.append((path, "t", times, [list(AWAY) if p is None else list(p.at) for _, p in keys]))
            if any(p is not None and p.angle for _, p in keys):
                found.append((path, f"r{self.pieces[name].axis}", times, [0.0 if p is None else p.angle for _, p in keys]))
        return found

    def show(self, speed: float = 1.0) -> None:
        """Into the viewer, and play it (the viewer's animation controls replay it)."""
        from ocp_vscode import Animation, show

        show(self.compound())
        movie = Animation()
        for path, action, times, values in self.tracks():
            movie.add_track(path, action, times, values)
        for t, title in self.steps:
            print(f"{t:5.1f} s  {title}")
        movie.animate(speed=speed)
