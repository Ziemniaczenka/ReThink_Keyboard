"""The pictures of docs/assembly.md (user, Dec 29, 2026): one for each step of a case's assembly movie (bench.assembly_movie()),
into docs/assets/assembly/<label>_<the step's first part>.png. In each: the case, what is already in it, and the step's parts
(orange) at the start of their way in, an arrow along it. Drawn here with numpy and Pillow (PNG, the same on every machine), not
with the viewer.

    used()      the steps docs/assembly.md shows: only these are drawn
    pictures()  the movie's steps drawn; `only`: some of them, by name
    names()     a movie's steps' names: the first part that moves; a part that moves again: _2, _3
    View        from where a step is seen, how it is turned
    draw()      one picture: meshes in place, the step's parts orange, arrows

Run it in a terminal after a change to a case or to the guide (some minutes, both cases at the same time):
    .venv/Scripts/python rethink_case/guide.py [E480|T420] [step ...]
"""

# %% Setup
# Setup: the library on sys.path, the imports
import math
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

LIB = Path(__file__).resolve().parents[1]  # ...\3D-models\build123d, the folder with rethink_case
if str(LIB) not in sys.path:  # the check keeps sys.path from growing on every rerun
    sys.path.insert(0, str(LIB))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from rethink_case.assembly import Movie, Piece, Pose, piece  # noqa: E402

GUIDE = LIB.parents[1] / "docs" / "assembly.md"
OUT = GUIDE.parent / "assets" / "assembly"
LABELS = ("E480", "T420")

# %% The look
WIDTH, OVER = 1000, 2  # px: a picture's width; drawn this many times bigger, then scaled down (smooth edges)
MARGIN, LEAST = 22.0, 120.0  # mm of case shown round what moves; a picture's least width
TALLEST = 0.75  # a picture's height, at most this much of its width
CASE, PRINTED, NOW = (214, 208, 196), (236, 214, 160), (238, 125, 40)  # the case, printed parts in it, the step's parts
COLORS = {"control board": (70, 150, 95), "adapter board": (70, 110, 190), "battery": (120, 120, 128), "keyboard": (75, 75, 80), "strip": (105, 105, 110), "cable": (245, 245, 245)}
ARROW, EDGE = (200, 30, 30), (45, 45, 45)
SHORTEST = 25  # px, in the big drawing: an arrow's shortest stretch
LIGHT = (0.35, 0.45, 0.82)  # from the right, from above, from the viewer


@dataclass(frozen=True)
class View:
    look: tuple[float, float, float]  # from where one looks, in K
    up: tuple[float, float, float] = (0.0, 0.0, 1.0)

    def axes(self) -> np.ndarray:
        """Its right, up and towards the viewer, as rows."""
        v = np.array(self.look) / np.linalg.norm(self.look)
        r = np.cross(self.up, v)
        r /= np.linalg.norm(r)
        return np.array([r, np.cross(v, r), v])


ABOVE = View((0.25, -0.75, 1.0))
REAR = View((-0.35, 1.0, 0.75))
BELOW = View((0.25, -0.75, -1.0), (0.0, 0.0, -1.0))  # the case upside down on the desk, its front to the viewer
VIEWS = (("switch slider", REAR), ("rear panel", REAR), ("screw", BELOW), ("strip", BELOW), ("leg", BELOW))  # else ABOVE


def view_of(name: str) -> View:
    return next((v for word, v in VIEWS if word in name), ABOVE)


# %% The steps
def names(movie: Movie) -> list[str]:
    found, seen = [], {}
    for moves in movie.moves:
        name = re.sub(r"[\W\d]+", "_", next(iter(moves))).strip("_")
        seen[name] = seen.get(name, 0) + 1
        found.append(name if seen[name] == 1 else f"{name}_{seen[name]}")
    return found


def used(label: str) -> tuple[str, ...]:
    """The steps docs/assembly.md has pictures of, for this case."""
    return tuple(dict.fromkeys(re.findall(rf"assembly/{label}_(\w+)\.png", GUIDE.read_text(encoding="utf-8"))))


def mesh(shape) -> np.ndarray:
    """A shape's triangles, (n, 3, 3)."""
    points, triangles = shape.tessellate(0.05, 0.3)
    return np.array([tuple(p) for p in points])[np.array(triangles)]


def placed(triangles: np.ndarray, p: Piece, pose: Pose) -> np.ndarray:
    """A piece's triangles at a pose: turned about its axis through its pivot, then moved."""
    a, k = math.radians(pose.angle), "xyz".index(p.axis)
    c, s = math.cos(a), math.sin(a)
    i, j = (k + 1) % 3, (k + 2) % 3
    turn = np.eye(3)
    turn[i, i], turn[i, j], turn[j, i], turn[j, j] = c, -s, s, c
    pivot = np.array(p.pivot)
    return (triangles - pivot) @ turn.T + pivot + np.array(pose.at)


# %% Drawing
def draw(bodies: list[tuple[np.ndarray, tuple[int, int, int]]], view: View, around: np.ndarray, arrows: list[np.ndarray]) -> Image.Image:
    """The bodies (triangles, colour), what lies `around` (points in K) in the middle, the arrows (paths, points in K) over them."""
    axes = view.axes()
    seen = around @ axes.T
    (x0, y0), (x1, y1) = seen[:, :2].min(0) - MARGIN, seen[:, :2].max(0) + MARGIN
    wide = max(x1 - x0, (y1 - y0) / TALLEST, LEAST)
    high = max(y1 - y0, wide * 0.5)
    left, top = (x0 + x1 - wide) / 2, (y0 + y1 + high) / 2
    w, h = WIDTH * OVER, int(WIDTH * OVER * high / wide)
    k = w / wide
    depth, body = np.full((h, w), -1e9, np.float32), np.zeros((h, w), np.int32)
    normal = np.zeros((h, w, 3), np.float32)
    for n, (triangles, _) in enumerate(bodies, 1):
        t = triangles @ axes.T
        t = np.stack([(t[..., 0] - left) * k, (top - t[..., 1]) * k, t[..., 2]], -1)
        low, up = t[..., :2].min(1), t[..., :2].max(1)
        t, m = t[in_view := (up[:, 0] >= 0) & (up[:, 1] >= 0) & (low[:, 0] < w) & (low[:, 1] < h)], triangles[in_view]
        out = np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]) @ axes.T
        size = np.linalg.norm(out, axis=1)
        for (a, b, c), o in zip(t[good := size > 1e-12], out[good] / size[good, None]):
            if o[2] <= 0:  # it looks away
                continue
            xs, ys = (a[0], b[0], c[0]), (a[1], b[1], c[1])
            c0, c1 = max(math.floor(min(xs)), 0), min(math.ceil(max(xs)) + 1, w)
            r0, r1 = max(math.floor(min(ys)), 0), min(math.ceil(max(ys)) + 1, h)
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-9 or c0 >= c1 or r0 >= r1:
                continue
            gx, gy = np.arange(c0, c1) + 0.5 - c[0], (np.arange(r0, r1) + 0.5 - c[1])[:, None]
            u = ((b[1] - c[1]) * gx + (c[0] - b[0]) * gy) / d
            v = ((c[1] - a[1]) * gx + (a[0] - c[0]) * gy) / d
            z = u * a[2] + v * b[2] + (1 - u - v) * c[2]
            there = depth[r0:r1, c0:c1]
            hit = (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1 + 1e-4) & (z > there)
            there[hit] = z[hit]
            body[r0:r1, c0:c1][hit] = n
            normal[r0:r1, c0:c1][hit] = o
    colors = np.array([(255, 255, 255)] + [c for _, c in bodies], np.float32)
    light = np.array(LIGHT) / np.linalg.norm(LIGHT)
    shade = np.where(body > 0, 0.5 + 0.5 * np.clip(normal @ light, 0, 1), 1.0)
    picture = colors[body] * shade[..., None]
    edge = np.zeros((h, w), bool)
    step = 2.5 / k  # mm: deeper than a slope seen from the side makes from one pixel to the next
    for one, other in ((np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1, :], np.s_[1:, :])):
        bend = ((normal[one] * normal[other]).sum(-1) < 0.85) & (body[one] > 0) & (body[other] > 0)
        jump = np.abs(depth[one] - depth[other]) > np.maximum(step / np.maximum(normal[one][..., 2], 0.1), 0.25)
        edge[one] |= (body[one] != body[other]) | bend | jump
    picture[edge] = EDGE
    image = Image.fromarray(picture.clip(0, 255).astype(np.uint8))
    pen = ImageDraw.Draw(image)
    for path in arrows:
        p = path @ axes.T
        p = np.stack([(p[:, 0] - left) * k, (top - p[:, 1]) * k], -1)
        kept = [p[0]]  # without the moves too short to see (the keyboard's last 1.8 would only bend the head)
        for q in p[1:]:
            if np.linalg.norm(q - kept[-1]) > SHORTEST:
                kept.append(q)
        p = np.array(kept)
        if len(p) > 1:
            _arrow(pen, p)
    image = image.resize((WIDTH, h // OVER), Image.LANCZOS)
    return image.quantize(128, dither=Image.Dither.NONE)


def _arrow(pen: ImageDraw.ImageDraw, p: np.ndarray, head: float = 34.0) -> None:
    """An arrow along the points, white round it."""
    d = p[-1] - p[-2]
    head = min(head, 0.6 * np.linalg.norm(p[-1] - p[0]) + 8)
    d /= np.linalg.norm(d)
    side, neck = np.array([-d[1], d[0]]), p[-1] - d * head * 0.8
    line = [tuple(q) for q in (*p[:-1], neck)]
    for color, more in (((255, 255, 255), 5), (ARROW, 0)):
        pen.line(line, fill=color, width=9 + 2 * more, joint="curve")
        tip = [p[-1] + d * more * 1.6, p[-1] - d * (head + more) + side * (head * 0.5 + more * 1.4), p[-1] - d * (head + more) - side * (head * 0.5 + more * 1.4)]
        pen.polygon([tuple(q) for q in tip], fill=color)


# %% The pictures
def pictures(movie: Movie, only: tuple[str, ...] = (), out: Path = OUT, meshes: dict | None = None) -> list[Path]:
    """The movie's steps as pictures (`only`: these, by names()); the files. meshes: a movie's from before (while trying looks)."""
    if unknown := sorted(set(only) - set(names(movie))):
        raise SystemExit(f"{movie.name}: no step {', '.join(unknown)}; there are: {', '.join(names(movie))}")
    out.mkdir(parents=True, exist_ok=True)
    meshes = {} if meshes is None else meshes
    everything = {p.name: p for p in (*movie.still, *movie.pieces.values())}

    def triangles(name: str) -> np.ndarray:
        if name not in meshes:
            meshes[name] = np.concatenate([mesh(shape) for shape, _, _ in everything[name].shapes])
        return meshes[name]

    rest, files = {p.name: Pose() for p in movie.still}, []
    for step, moves in zip(names(movie), movie.moves):
        if not only or step in only:
            bodies = [(placed(triangles(n), everything[n], pose), _color(n)) for n, pose in rest.items() if n not in moves]
            around, arrows, inside = [], [], []
            for n, poses in moves.items():
                p, t = everything[n], triangles(n)
                bodies.append((placed(t, p, poses[0]), NOW))
                box = np.array([t.min((0, 1)), t.max((0, 1))])
                around += [placed(box[None], p, pose)[0] for pose in poses]
                arrows.append(np.concatenate([placed(box.mean(0)[None, None], p, pose)[0] for pose in poses]))
                inside.append(box)
            arrows = [a for a, b in zip(arrows, inside) if not any(_within(b, o) for o in inside if o is not b)]  # the battery goes with its envelope
            file = out / f"{movie.name}_{step}.png"
            draw(bodies, view_of(step), np.concatenate(around), arrows).save(file, optimize=True)
            files.append(file)
        rest.update({n: poses[-1] for n, poses in moves.items()})
    return files


def _within(box: np.ndarray, other: np.ndarray) -> bool:
    return bool((box[0] >= other[0] - 0.5).all() and (box[1] <= other[1] + 0.5).all() and np.ptp(box, 0).prod() < np.ptp(other, 0).prod())


def _color(name: str) -> tuple[int, int, int]:
    return CASE if name == "case" else COLORS.get(re.split(r",| \d", name)[0], PRINTED)


def movie_of(label: str) -> Movie:
    """A case's assembly movie; the E480's with the Control Board's cables in their folds (e480_case.ffc_paths())."""
    from rethink_case.bench import assembly_movie

    if label == "T420":
        from rethink_case.cases.t420_case import DIMS, t420_case

        return assembly_movie(DIMS, t420_case(), label)
    from build123d import Compound

    from rethink_case.cases.e480_case import DIMS, e480_case, ffc_paths

    movie = assembly_movie(DIMS, e480_case(), label)
    cables = [piece(f"cable {k}", Compound(children=path.pieces()), "white") for k, path in ffc_paths().items()]
    movie.add(*cables)
    at = next(k for k, moves in enumerate(movie.moves) if "adapter board" in moves) + 1
    movie.moves.insert(at, {c.name: [Pose()] for c in cables})
    return movie


def _make(label: str, only: tuple[str, ...]) -> list[Path]:
    return pictures(movie_of(label), only or used(label))


if __name__ == "__main__":
    labels = [a for a in sys.argv[1:] if a in LABELS] or LABELS
    steps = tuple(a for a in sys.argv[1:] if a not in LABELS)
    with ProcessPoolExecutor() as pool:
        for files in pool.map(_make, labels, [steps] * len(labels)):
            print(*files, sep="\n")
