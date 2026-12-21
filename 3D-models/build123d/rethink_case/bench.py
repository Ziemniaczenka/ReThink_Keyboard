"""The bench: what a variant's cells run on its case (split out of cases/t420.py, Dec 21, 2026). Each function takes any
Case; the variant's file (cases/t420.py) keeps a short cell per function with its switches.

    preview()        the case, the parts, the bars, the legs, the slicer's helpers in the viewer
    cells_in_hole()  battery cells in their envelopes, the keyboard's room over them
    assembly_movie() the case put together step by step
    stackup(), check(), small_features(), angles(), crops()
    legs_coupon()    the legs' coupon, molds and parts: shown and exported
    export_case()    the case, the bars, another cell's envelope; export_crops() the crops
"""

import math
import re
import time
from dataclasses import replace

from build123d import Box, Compound, Pos, Vector

from rethink_case.case import Case
from rethink_case.features.battery import battery_home, cell_at
from rethink_case.features.dims import Dims

PART_COLORS = {"keyboard": "gray", "control board": "seagreen", "battery": "orange", "adapter board": "royalblue"}
LOOKS = {"case": ("khaki", 1), "fuzzy skin": ("violet", 0.3), "supports": ("green", 0.8)}
FORMATS = ("step", "3mf")


def _show(rows) -> None:
    """rows of (shape, name, color, alpha) in the viewer."""
    from ocp_vscode import show

    objs, names, colors, alphas = zip(*rows)
    show(*objs, names=list(names), colors=list(colors), alphas=list(alphas))


def preview(case: Case, bars: bool = True, legs_open: bool = True, rooms: bool = False, printing: bool = True, prototype=None) -> None:
    """The case, the keyboard and the parts in it. bars: the bars, panels, windows and legs in their places (legs_open:
    the folding legs open too, see-through); rooms: what the case is cut by; printing: the slicer's helpers
    (printing.py); prototype: a shape to compare with (a ghost)."""
    start = time.time()
    body = case.body
    print(f"built in {time.time() - start:.0f} s: {len(body.faces())} faces, {body.volume / 1000:.0f} cm3")
    rows = [(body, "case", "khaki", 1)]
    rows += [(shape, name, PART_COLORS.get(name, "black"), 1) for name, shape in case.parts().items()]
    if bars:
        rows += [(bar, name, "sandybrown", 1) for name, bar in case.bars.items()]  # "control board: bar", ...
        rows += [(w, f"{name}: windows", "lightcyan", 0.8) for name, w in case.windows.items()]
        rows += [(s, name, "dimgray", 1) for name, s in case.strips().items()]
        for name, (leg, cap) in case.folding_legs().items():
            rows += [(leg, name, "sandybrown", 1), (cap, f"{name}: cap", "dimgray", 1)]
        if legs_open:
            for name, (leg, cap) in case.folding_legs(open=True).items():
                rows += [(leg, f"{name}, open", "sandybrown", 0.4), (cap, f"{name}, open: cap", "dimgray", 0.4)]
    if rooms:
        rows += [(room, f"{name}: room", PART_COLORS[name], 0.2) for name, room in case.rooms.items()]
        rows += [(layer.solid, f"layer: {layer.under} / {layer.over}", "red", 0.6) for layer in case.layers]
    if printing:
        from rethink_case.printing import fuzzy_skin, supports

        rows += [(fuzzy_skin(case), "printing: fuzzy skin", "violet", 0.3)]
        if (enforcers := supports(case)) is not None:
            rows += [(enforcers, "printing: supports", "green", 0.8)]
    if prototype is not None:
        rows += [(prototype, "prototype: case", "lightgray", 0.15)]
    _show(rows)


def cells_in_hole(case: Case, dims: Dims, envelope_for, cells) -> None:
    """Each battery cell ((cell, color), ...) in its envelope (envelope_for(cell)), and the keyboard's room over them
    (the keyboard's negative volume: what it cuts into the case; red) with where they meet it (user, Dec 18: is the
    collision fatal?)."""
    from rethink_case.parts.battery import framework_battery

    kb, up = case.keyboard, case.up
    hx0, hy0, hx1, hy1, _, _ = battery_home(dims, kb, framework_battery())
    region = Pos((hx0 + hx1) / 2, (hy0 + hy1) / 2 - 5.0, 0.0) * Box(hx1 - hx0 + 20.0, hy1 - hy0 + 20.0, 20.0)
    keyboard = kb.keepout(up=up) & region  # the keyboard's room round the hole
    rows = [(keyboard, "keyboard: room", "red", 0.25)]
    for cell, color in cells:
        cell = replace(cell, headroom=dims.headroom)  # its room 7.0 high (user, Dec 18)
        at, envelope = cell_at(dims, cell), envelope_for(cell)
        room = at * cell.keepout(up=up)  # with its swell (headroom)
        rows += [(at * cell.shape(), f"{cell.name[:20]}: cell", color, 1), (room, f"{cell.name[:20]}: cell's room (swell)", color, 0.2)]
        rows += [(envelope, f"{cell.name[:20]}: envelope", "sandybrown", 0.6)]
        for name, shape in (("envelope", envelope), ("cell", at * cell.shape()), ("cell's room with swell", room)):
            meet = shape & keyboard
            v = meet.volume if meet is not None else 0.0
            if v > 1e-3:
                rows += [(meet, f"{cell.name[:20]}: {name} meets the keyboard", "red", 1)]
                b = meet.bounding_box()
                print(f"{cell.name[:24]:24} {name:24} into the keyboard {v:7.1f} mm3: x {b.min.X:.2f}..{b.max.X:.2f}, y {b.min.Y:.2f}..{b.max.Y:.2f}, z {b.min.Z:.2f}..{b.max.Z:.2f}")
            else:
                print(f"{cell.name[:24]:24} {name:24} clear of the keyboard")
    _show(rows)


def stackup(case: Case) -> None:
    """What's where in z, the bottom and what sets it."""
    x0, x1, y0, y1 = case.extent
    print(f"outline {x1 - x0:.2f} x {y1 - y0:.2f} (x {x0:.2f}..{x1:.2f}, y {y0:.2f}..{y1:.2f})")
    print(f"{'':52} {'lowest':>8} {'highest':>8}")
    for what, z0, z1 in case.stackup():
        print(f"{what:52} {z0:8.2f} {z1:8.2f}")
    print("height on the desk:", ", ".join(f"{k} {v:.2f}" for k, v in case.heights().items()))
    print("the underside needs (along the desk's up, the lowest sets it):")
    for what, z in sorted(case.lowest.items(), key=lambda kv: kv[1]):
        print(f"  {what:28} {z:8.2f}")


def check(case: Case, leg_tilt: float | None = None) -> None:
    """Valid, the parts at rest, the ways out, thin places, standoffs, the bars, overhangs, the printer. leg_tilt: what
    the open legs should give."""
    from rethink_case.checks import H2D, fits, overhangs, overlaps, problems
    from rethink_case.printing import ceilings

    body = case.body
    print("problems:", problems(body) or "none", f"| {len(body.solids())} solid(s)")
    print("parts touching the case:", overlaps(case.parts(), {"case": body}) or "none")
    print("ways out through the top, outside the keyboard's opening:", case.cuts_top() or "none")
    for layer in case.layers:
        print(f"thin layer removed: {layer.thickness:.2f} between {layer.under} (under) and {layer.over}, {layer.area:.0f} mm2")
    print("rooms closer than 1 mm:", case.thin_walls() or "none")
    for post, rooms in case.standoffs().items():
        print(f"standoff under {post}: {'the case' if not rooms else 'cut by ' + ', '.join(rooms)}")
    for name, bar in case.bars.items():
        size = bar.bounding_box().size
        snaps = ", ".join(f"{s} beta {beta:g}" for (_, beta), s in zip(case.snaps[name], case.snap_sizes[name]))
        print(f"{name}: {size.X:.1f} x {size.Y:.1f} x {size.Z:.2f}, {bar.volume / 1000:.2f} cm3, snaps {snaps or 'none'}, problems: {problems(bar) or 'none'}")
    print("bars touching the case or a part at rest, or each other (without the snaps' pins):", case.bars_touching() or "none")
    print("bars that can't be lifted out (the ones that should):", case.bars_stuck() or "none")
    if case.spec.legs:
        print(f"legs open: the case leans back {case.leg_tilt():.2f}°" + (f" (asked {leg_tilt:g}°)" if leg_tilt is not None else ""))
    print("notes:", case.notes or "none")
    ok, size = fits(body, case.frames.kb_to_print, H2D)
    print(f"fits the {H2D.name}: {ok} ({size.X:.1f} x {size.Y:.1f} x {size.Z:.1f})")
    print(f"overhangs steeper than 45° (print_angle {case.frames.print_angle:g}), the biggest:")
    for o in overhangs(body, case.up)[:8]:
        c = o.center
        print(f"  {o.area:8.0f} mm2, worst {o.worst:4.0f}°, around ({c.X:7.1f}, {c.Y:7.1f}, {c.Z:5.1f})")
    found = ceilings(case)
    print("ceilings (faces that look down while printing):", ", ".join(f"{sum(c.kind == k for c in found)} {k}" for k in ("bridge", "ledge", "support")))
    for c in (c for c in found if c.kind == "support"):  # the supports file holds their loose parts
        m = c.face.center()
        print(f"  needs support: {sum(p.area for p in c.loose):6.0f} of {c.face.area:6.0f} mm2, {c.size[0]:5.1f} x {c.size[1]:5.1f}, around ({m.X:7.1f}, {m.Y:7.1f}, {m.Z:5.1f})")


def small_features(case: Case, known: int) -> None:
    """Every face of the case smaller than 1 mm² or narrower than 0.3 that isn't a cutter's own (a socket's chamfer, a
    hook's end: Case.small_features; user, Dec 18: the slivers, jogs and blocks where two features nearly meet, each
    then fixed by a rule in the feature that makes it), with the cutters it lies on or touches ("the block": the
    outside); in red over the case (see-through). The bars' small faces listed too."""
    from rethink_case.checks import small_faces

    found = case.small_features()
    print(f"{len(found)} small faces in the case (not a cutter's own; {known} known):")
    for f in sorted(found, key=lambda f: (f["at"][0], f["at"][1])):
        x, y, z = f["at"]
        print(f"  ({x:7.2f}, {y:7.2f}, {z:6.2f}) {f['area']:6.3f} mm2, {f['width']:.3f} wide: {', '.join(f['by']) or 'the block'}")
    for key, part in case.bars.items():
        print(f"{key}: {len(small_faces(part))} small faces (its rounds, its pins' details)")
    _show([(case.body, "case", "khaki", 0.3), (Compound([f["face"] for f in found]), "small faces", "red", 1.0)])


def angles(make, kb_angles, prints, shown: str) -> None:
    """Every kb_angle x print direction (make(angle, on): the case) in a table, and the cases printed on `shown` side by
    side on the desk. The first run builds the new sweeps (minutes per new print_angle - kb_angle), then they come from
    the cache."""
    print(f"{'kb':>4} {'on':7} {'valid':5} {'front':>6} {'rear':>6} {'set by':14} {'cm3':>5} {'g PETG':>6} {'print size':>21} {'ceilings':>9} {'slopes':>7}  (mm2 steeper than 45°)")
    rows = []
    for angle in kb_angles:
        for on in prints:
            c = make(angle, on)
            s = c.summary()
            size = " x ".join(f"{v:.0f}" for v in s["size"])
            print(f"{angle:4g} {on:7} {str(s['valid']):5} {s['front']:6.1f} {s['rear']:6.1f} {s['set_by']:14} {s['volume']:5.0f} {s['filament']:6.0f} "
                  f"{size:>21} {s['ceilings']:9.0f} {s['slopes']:7.0f}" + ("" if s["fits"] else "  doesn't fit"))  # fmt: skip
            for note in c.notes:
                print(f"{'':13}note: {note}")
        c = make(angle, shown)  # on the desk
        at = Pos(0, len(rows) * 100, 0) * c.frames.kb_to_desk
        rows += [(at * c.body, f"case at {angle:g}°", "khaki", 1), (at * c.keyboard.body(), f"keyboard at {angle:g}°", "gray", 1)]
    _show(rows)


def crops(case: Case, extents: dict, label: str) -> dict:
    """The crops of the case, turned for printing and on the bed, side by side, each with the slicer's helpers in its
    place (user, Dec 13: printing.py, crop=): the fuzzy skin's band, the supports. name -> the crop as it prints."""
    from rethink_case.checks import problems
    from rethink_case.printing import printed

    made, rows, x = {}, [], 0.0
    for name, extent in extents.items():
        made[name] = printed(case, f"{label} crop: {name}", crop=extent)
        body, *helpers = made[name].children
        bb = body.bounding_box()
        print(f"{name:18} {bb.size.X:5.1f} x {bb.size.Y:5.1f} x {bb.size.Z:5.1f}, {body.volume / 1000:5.1f} cm3, problems: {problems(body) or 'none'}, "
              f"helpers: {', '.join(h.label for h in helpers) or 'none'}")  # fmt: skip
        at = Pos(x - bb.min.X, 0, 0)  # side by side, 10 apart
        x += bb.size.X + 10.0
        rows += [(at * body, name, *LOOKS["case"])] + [(at * h, f"{name}: {h.label}", *LOOKS[h.label]) for h in helpers]
    _show(rows)
    return made


def export_case(cases: dict, out, label: str, on: str, envelopes: dict | None = None) -> None:
    """The case at each angle (cases: angle -> Case) into the folder `out` (STEP and 3MF), turned for printing and on the bed, with
    the slicer's helpers: one object with the parts "case", "fuzzy skin" (a modifier) and "supports" (support
    enforcers), see printing.py; each bar and panel (one file when it's the same at every angle, user Dec 11; a panel
    one object with the parts "part", "windows" on the second filament and "supports" under its tongue, user Dec 15:
    printing.printed_bar); envelopes for other cells (file name -> shape). A file changes only when the geometry did."""
    from cad_tools import export

    from rethink_case.checks import same
    from rethink_case.frames import on_bed
    from rethink_case.printing import SLICER_PARTS, printed, printed_bar

    def remove(*patterns: str, keep: tuple[float, ...] = ()) -> None:
        """Delete the files an earlier export wrote under these names (globs without the extension: now they're written
        under others), but those for an angle in `keep` (the "...deg" in the name)."""
        for pattern in patterns:
            for old in sorted(p for fmt in FORMATS for p in out.glob(f"{pattern}.{fmt}")):
                angle = re.search(r"_(-?\d+(?:\.\d+)?)deg", old.stem)
                if not (angle and float(angle.group(1)) in keep):
                    old.unlink()
                    print(f"  {old.name}: removed")

    pieces, kinds, keep = {}, {}, tuple(cases)  # file name -> {angle: the piece as it prints}; -> its parts' types (or None)
    remove(f"{label}_case_*deg*", keep=keep)  # angles parked (user, Dec 13)
    for angle, c in cases.items():
        for note in c.notes:  # e.g. a snap fit left out: its bar exports without the pin
            print(f"  {label} at {angle:g}°: {note}")
        stem = f"{label}_case_{angle:g}deg"
        export(printed(c, f"{label} case {angle:g}deg"), out / stem, formats=FORMATS, parts=SLICER_PARTS)
        remove(f"{stem}_fuzzy_skin", f"{stem}_supports")  # files of their own before Dec 14
        for spec in c.spec.bars:  # with windows or supports: one object, its parts typed (user, Dec 15)
            stem = f"{label}_{spec.key.replace(': ', '_').replace(' ', '_')}"
            typed = bool(spec.windows or spec.supports)
            shape = printed_bar(c, spec.key, f"{label} {spec.key}") if typed else c.bars_printed()[spec.key][0]
            pieces.setdefault(stem, {})[angle] = shape
            kinds[stem] = SLICER_PARTS if typed else None
    for stem, shapes in pieces.items():  # the same at every angle: one file without the angle
        first = next(iter(shapes.values()))
        if all(same(first, shape) for shape in shapes.values()):
            export(first, out / stem, formats=FORMATS, parts=kinds[stem])
            remove(f"{stem}_*deg")
        else:
            for angle, shape in shapes.items():
                export(shape, out / f"{stem}_{angle:g}deg", formats=FORMATS, parts=kinds[stem])
            remove(stem, f"{stem}_*deg", keep=keep)
    for name, shape in (envelopes or {}).items():
        export(on_bed(shape, Pos()), out / name, formats=FORMATS)


def export_crops(case: Case, extents: dict, out, label: str, angle: float, on: str) -> None:
    """The crops (as crops() makes them) into the folder `out`; crops an earlier export wrote that aren't in `extents` any more go."""
    from cad_tools import export

    from rethink_case.printing import SLICER_PARTS, printed

    made = set()
    for name, extent in extents.items():
        stem = f"{label}_crop_{name.replace(' ', '_')}_{angle:g}deg_on_{on}"
        export(printed(case, f"{label} crop: {name}", crop=extent), out / stem, formats=FORMATS, parts=SLICER_PARTS)
        made.add(stem)
    for old in sorted(out.glob(f"{label}_crop_*")):  # helpers' own files (Dec 13) too
        if old.stem not in made:
            old.unlink()
            print(f"  {old.name}: removed")


def assembly_movie(dims: Dims, case: Case, label: str):
    """The case put together step by step (user, Dec 11): a Movie (assembly.py) for the viewer. The case stands
    still, see-through. The CB along its way in; the slider from the rear, then to its USB-C end while the rear
    panel goes on (turned, its left end in, slid left, its right end pressed in), then back; the top panel (tilted,
    its tongue first); the CB's bar; the battery in its envelope; its bar; the AB along its way and its bar; the
    keyboard (its way in: slid, then turned); its screws; the strips, the folding legs."""
    from rethink_case.assembly import Movie, Pose, piece, way_in

    bays = {b.name: b for b in case.spec.bays}
    colors = {"control board": "seagreen", "battery": "orange", "adapter board": "royalblue"}
    movie = Movie(label, still=(piece("case", case.body, "khaki", 0.35),))
    for name, bay in bays.items():
        turns = [k for k, m in enumerate(bay.removal) if not hasattr(m, "vector")]  # it turns about its axis, where it is at rest
        slid = sum((Vector(*m.vector) for m in bay.removal[: turns[0]]), Vector()) if turns else Vector()
        pivot = tuple(bay.removal[turns[0]].axis.position - slid) if turns else (0.0, 0.0, 0.0)
        movie.add(piece(name, bay.shape(), colors[name], pivot=pivot, axis="x" if turns else "z"))

    def bar(name, **kw):
        extra = ((case.windows[name], "lightcyan", 0.8),) if name in case.windows else ()
        return piece(name, case.bars[name], "sandybrown", extra=extra, **kw)

    rear_panel, top_panel = (case.bars[f"control board: {n}"].bounding_box() for n in ("rear panel", "top panel"))
    x0 = rear_panel.min.X + dims.rear_tongue[0]  # both panels' left end, without the rear panel's tongue
    hs = case.snaps["control board: rear panel"][0][0].position.Z  # the rear panel's middle
    slide = dims.rear_tongue[0] + dims.tongue_slot  # as far as its tongue goes under the case
    movie.add(
        bar("control board: switch slider"),
        bar("control board: rear panel", pivot=(x0, case.extent[3] - dims.rear_panel, hs), axis="z"),
        bar("control board: top panel", pivot=(x0, top_panel.center().Y, case.top - dims.top_panel + dims.top_tongue[1]), axis="y"),
        *(bar(name) for name in ("control board: bar", "battery: envelope", "battery: bar", "adapter board: bar")),
    )
    kb = case.keyboard
    back, turn = kb.spec.removal  # its way out: back, then the front up about an axis along X
    pivot = turn.axis.position - Vector(*back.vector)  # the axis on the keyboard where it rests
    tilt = turn.angle * turn.axis.direction.X  # about +X
    movie.add(piece("keyboard", kb.body(), "gray", pivot=tuple(pivot), axis="x"))
    screws = [f"screw {k}" for k, s in enumerate(kb.screws(), 1)]
    movie.add(*(piece(name, s, "black") for name, s in zip(screws, kb.screws())))
    strips = case.strips() if case.spec.legs else {}
    legs = case.folding_legs() if case.spec.legs else {}
    movie.add(*(piece(name, s, "dimgray") for name, s in strips.items()))
    movie.add(*(piece(name, body, "sandybrown", extra=((cap, "dimgray", 1.0),)) for name, (body, cap) in legs.items()))

    down, usb_end = [Pose((0, 0, 20)), Pose()], Pose((dims.switch_travel, 0, 0))
    movie.step("the control board: down into its way, back into its place", {"control board": way_in(bays["control board"].removal)})
    movie.step("the switch slider: in from the rear, its fork onto the switch's knob", {"control board: switch slider": [Pose((0, 25, 0)), Pose()]})
    movie.step("the slider to its USB-C end: out of the rear panel's way", {"control board: switch slider": [Pose(), usb_end]})
    rear_way = [Pose((slide, 25, 0), dims.rear_turn_in), Pose((slide, 0, 0), dims.rear_turn_in), Pose((0, 0, 0), dims.rear_turn_in), Pose()]
    movie.step("the rear panel: turned, its left end in, slid left (its tongue under the case), its right end pressed in", {"control board: rear panel": rear_way})
    movie.step("the slider back", {"control board: switch slider": [usb_end, Pose()]})
    top_way = [Pose((2.5, 0, 25), -dims.top_tilt_in), Pose((2.5, 0, 0), -dims.top_tilt_in), Pose((0, 0, 0), -dims.top_tilt_in), Pose()]
    movie.step("the top panel: tilted, its tongue under the case, its right end pressed down", {"control board: top panel": top_way})
    movie.step("the control board's bar: pressed onto its pins", {"control board: bar": down})
    cell = way_in(bays["battery"].removal)
    movie.step("the battery in its envelope: down, back into its hole (its cable into the CB)", {"battery": cell, "battery: envelope": cell})
    movie.step("the battery's bar", {"battery: bar": down})
    movie.step("the adapter board: its rear edge up, its front under the palm rest, down, forward into its place", {"adapter board": way_in(bays["adapter board"].removal)})
    movie.step("the adapter board's bar", {"adapter board: bar": down})
    a, b = math.radians(abs(tilt)), Vector(*back.vector)
    out = Vector(0, -30 * math.cos(a), 30 * math.sin(a))  # in its own tilted plane: forward and up
    keyboard_way = [Pose(tuple(b + out + Vector(0, 0, 25)), tilt), Pose(tuple(b + out), tilt), Pose(tuple(b), tilt), Pose(tuple(b)), Pose()]
    movie.step("the keyboard: tilted, its rear under the rear lip, dropped flat, slid forward", {"keyboard": keyboard_way})
    movie.step("its screws, from below", {name: [Pose((0, 0, -15)), Pose()] for name in screws})
    if strips:
        movie.step("the strips: bowed, both tabs in, pressed flat", {name: [Pose((0, 0, -10)), Pose()] for name in strips})
    if legs:
        movie.step("the folding legs: in at an angle, one peg first, folded", {name: [Pose((0, 0, -15)), Pose()] for name in legs})
    return movie


# %% Preview
# Preview: the case (see-through), the keyboard and the parts in it, the bars and panels, the feet, the prototype


def legs_coupon(strip, leg, springs, hole_walls, out=None, label: str = "case") -> None:
    """The legs' coupon (legs.coupon: a block of case with one folding leg's pocket and one strip's slot), printed on
    its underside; a leg for each of `springs` (PETG; and with a TPU cap, 2 filaments); the molds (PETG, open up): the
    strips' and the caps'. Shown in the coupon's frame: the strip in its slot, the leg folded and open (see-through),
    its cap; beside it the cap's mold with a leg in it. Exported into the folder `out` (None: not)."""
    from rethink_case.legs import coupon, coupon_strip_at

    block = coupon(strip, leg, hole_walls=hole_walls)
    strip_at = coupon_strip_at(strip, leg)
    body, cap = leg.body(), leg.cap_part()
    cap_mold, strip_mold = leg.mold(1), strip.mold()
    bb = block.bounding_box()
    print(f"coupon {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}, {block.volume / 1000:.1f} cm3, valid {block.is_valid}; "
          f"leg {leg.length:.2f} from its axis, {leg.reach:.2f} under the underside open, "
          f"its cap {cap.volume:.0f} mm3; strip needs {strip.needs:.1f} of case, {strip.part().volume:.0f} mm3")  # fmt: skip
    stand = Pos(60, 0, -cap_mold.bounding_box().min.Z)  # the mold on the table, beside the coupon
    in_mold = stand * leg.in_mold()
    rows = [(block, "coupon", "khaki", 1), (strip_at * strip.part(), "strip", "dimgray", 1)]
    for angle, name, alpha in ((0, "folded", 1), (leg.open_angle, "open", 0.35)):
        rows += [(leg.pose(angle) * body, f"leg {name}", "steelblue", alpha), (leg.pose(angle) * cap, f"cap {name}", "dimgray", alpha)]
    rows += [(stand * cap_mold, "cap mold", "khaki", 0.5), (in_mold * body, "leg in the mold", "steelblue", 1), (in_mold * cap, "cap in the mold", "dimgray", 1)]
    _show(rows)
    if out is None:
        return

    from cad_tools import export

    from rethink_case.printing import SLICER_PARTS

    def write(shape, name: str, parts=None) -> None:
        children = [shape] if not isinstance(shape, dict) else [s for s in shape.values()]
        if isinstance(shape, dict):
            for key, s in shape.items():
                s.label = key
        else:
            shape.label = f"{label} {name}"
        export(Compound(label=f"{label} {name}", children=children), out / f"{label} {name}".replace(" ", "_"), formats=FORMATS, parts=parts)

    write(block, "legs coupon")
    write(strip.printed(), f"strip {strip.length:g}")
    for spring in springs:
        write(replace(leg, spring=spring).printed(), f"folding leg cap spring {spring:.1f}", SLICER_PARTS)  # with its support
        # the same with its cap printed in TPU (user, Dec 17: until the silicone comes): one object, 2 filaments
        write(replace(leg, spring=spring).printed(cap=True), f"folding leg tpu cap spring {spring:.1f}", SLICER_PARTS)
    write(strip_mold, f"strip mold {strip.length:g}")
    write(leg.mold_printed(2), "leg cap mold")
