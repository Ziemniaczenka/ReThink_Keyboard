"""
12-pin FFC Cable guide, based on one component template.

Snap fit into Adapter board,
ensures aligment of 12-pin tabbed connector inside 14-pin socket.

Cells: Setup → Snap leg → The component → Reference → Preview → Check.
The last three run only when you run THIS file (not when a design file imports it).
"""

# %% Setup
from math import sqrt
from types import SimpleNamespace
from pathlib import Path

from build123d import *


# %% Snap leg: a sub-part with its own parameters
class SplitSnapLeg(BasePartObject):
    """Split snap leg for a round PCB hole: two prongs, hooks under the board.

    Origin: hole center on the board's TOP face, where the leg meets the part above.
            The shank goes down (-Z) through the board, the hook hangs below it.
    Joint:  "hole" at the origin.
    """

    def __init__(
        self,
        pin_d: float = 2.0,  # pin diameter
        hook_d: float = 2.4,  # catches under the board
        board_t: float = 1.6, # board thickness
        hook_h: float = 0.8,  # how far the hook hangs below the board
        ledge: float = 0.2,  # height of the slope from pin_d out to hook_d
        tip_d: float = 2.0,  # tip diameter (for guide chamfer)
        slot_w: float = 0.5, # cut width
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
    ):
        if hook_d <= pin_d:
            raise ValueError(f"hook_d {hook_d} must be bigger than pin_d {pin_d}")
        if slot_w >= pin_d / 2:
            raise ValueError(f"slot_w {slot_w} leaves prongs too thin for pin_d {pin_d}")

        r, R, rt = pin_d / 2, hook_d / 2, tip_d / 2
        b = -board_t  # board bottom
        # half profile (radius, z), revolved around Z
        pts = [(0, 0), (r, 0), (r, b), (R, b - ledge), (R, b - hook_h + (R - rt)), (rt, b - hook_h), (0, b - hook_h)]
        leg = revolve(Plane.XZ * Polygon(*pts, align=None), Axis.Z)  # align=None: keep MY coordinates
        leg -= Box(slot_w, hook_d + 1, board_t + hook_h, align=(Align.CENTER, Align.CENTER, Align.MAX))
        leg &= Box(hook_d + 1, pin_d, 2 * (board_t + hook_h))  # flats: hooks only across the slot (X), where prongs bend

        super().__init__(part=leg, rotation=rotation, align=align, mode=mode)
        self.label = "split snap leg"
        self.p = SimpleNamespace(pin_d=pin_d, hook_d=hook_d, board_t=board_t, hook_h=hook_h, ledge=ledge, tip_d=tip_d, slot_w=slot_w)
        RigidJoint("hole", self, Location())


# %% The component
class FfcGuide(BasePartObject):
    """FFC guide over the XF3M 14-pin socket, snapped into 2 holes and the front edge of the board.

    Origin:  PCB bottom face, midway between the 2 Ø2.2 holes (MOUNT in the Reference cell).
             X along the line through the holes, Z up, the board's front edge at y = edge_y.
    Built from 3 sketches:
        TOP    outline (chamfered corners, side notches) minus the window over the socket
        SIDE   the block on the board + the lip down the board edge + its hook under the board
        FRONT  the cable opening
        guide = TOP extrudet intersect SIDE extruded - back pocket - FRONT opening + 2 x SplitSnapLeg
    Joints:  "pcb" at the origin: connect it to a joint at MOUNT on the board.
    Helpers: keepout(gap)
    """

    def __init__(
        self,
        # --- board
        board_t: float = 1.6,  # board thickness
        hole_pitch: float = 20.0,  # holes spacing
        edge_y: float = -12.0,  # board front edge
        # --- TOP sketch (y values in guide coordinates)
        width: float = 24.5, # max width
        back_y: float = 2.5, # extend from pin 
        chamfers: tuple[float, float] = (1.2, 1.5),  # outline corners: front, back
        notch: tuple[float, float, float] = (0.75, -9, -3),  # side notches (45°): depth, from y, to y
        window: tuple[float, float, float] = (19.0, -9.65, -1.25),  # width, front y, back y. Socket: ±9.3, -9.15..-2.75
        window_chamfers: tuple[float, float] = (0.5, 2.0),  # front, back corners
        # --- SIDE sketch (heights from the board's top face)
        height: float = 2.2,  # height above the PCB
        lip_t: float = 1.0,  # front lip thickness
        lip_gap: float = 0.1,  # between lip and board edge
        hook: float = 0.5,  # how far the lip hooks under the board
        hook_h: float = 0.8, # hook thickness
        hook_play: float = 0.1,  # gap between the board's bottom face and the hook
        pocket_h: float = 1.4,  # under the back part, over the small parts behind the socket
        # --- FRONT sketch
        slot: tuple[float, float, float] = (14.5, 0.7, 0.8),  # cable opening: width, bottom (from board top), height
        slot_x: float = 0.0,  # shift the opening along the pins (0 = centered on the socket)
        relief_r: float = 0.15,  # relief circles in the opening's corners (sharp corners print too small)
        flare: float = 0.3,  # opening expansion 
        flare_l: float = 1.2, # lenght of the expansion chamfer
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
    ):
        t, top = board_t, board_t + height  # z of the board top, z of the guide top
        lip_in = edge_y - lip_gap  # inner face of the lip
        front_y = lip_in - lip_t  # front face of the guide
        hook_top = -hook_play  # just below the board's bottom face (z = 0)
        hook_bot = hook_top - hook_h
        win_w, win_front, win_back = window
        slot_w, slot_z, slot_h = slot

        # 1. Validate: fail early, say what's wrong
        if abs(slot_x) + slot_w / 2 + flare > win_w / 2:
            raise ValueError(f"the opening ({slot_w} + flare, at x={slot_x}) is wider than the window ({win_w})")
        if slot_z - flare <= 0 or slot_z + slot_h + flare >= height:
            raise ValueError(f"the flared opening (z {slot_z}..{slot_z + slot_h} ± {flare}) cuts through the bottom or top")
        if hole_pitch / 2 + 1.0 > width / 2:
            raise ValueError(f"legs at ±{hole_pitch / 2} stick out of a guide {width} wide")

        # 2. Geometry at the origin, algebra mode
        # TOP sketch (XY): outline with chamfered corners and side notches, minus the window
        outline = Pos(0, (front_y + back_y) / 2) * Rectangle(width, back_y - front_y)
        outline = chamfer(outline.vertices().group_by(Axis.Y)[0], length=chamfers[0])  # front corners
        outline = chamfer(outline.vertices().group_by(Axis.Y)[-1], length=chamfers[1])  # back corners
        depth, y0, y1 = notch
        notch_l = Pos(-width / 2, (y0 + y1) / 2) * Rot(Z=-90) * Trapezoid(y1 - y0, depth, 45, align=(Align.CENTER, Align.MIN))
        outline -= [notch_l, mirror(notch_l, Plane.YZ)]
        win = Pos(0, (win_front + win_back) / 2) * Rectangle(win_w, win_back - win_front)
        win = chamfer(win.vertices().group_by(Axis.Y)[0], length=window_chamfers[0])
        win = chamfer(win.vertices().group_by(Axis.Y)[-1], length=window_chamfers[1])
        top_sketch = outline - win

        # SIDE sketch (YZ, local x = Y, local y = Z): block on the board, lip down the edge, hook under it
        side_sketch = Polygon(
            (front_y, top), (back_y, top), (back_y, t),  # top, back
            (lip_in, t), (lip_in, hook_top),  # underside of the block, inner face of the lip
            (edge_y + hook, hook_top), (edge_y + hook, hook_bot), (front_y, hook_bot),  # the hook
            align=None,
        )  # fmt: skip

        # intersect extrusions
        guide = Pos(0, 0, hook_bot) * extrude(top_sketch, amount=top - hook_bot)
        guide &= extrude(Plane.YZ * side_sketch, amount=width / 2, both=True)

        # pocket under the back part: as wide as the window's back edge, open at the back
        pocket_w = win_w - 2 * window_chamfers[1]
        guide -= Pos(0, (win_back + back_y) / 2, t) * Box(pocket_w, back_y - win_back + 1, pocket_h, align=(Align.CENTER, Align.CENTER, Align.MIN))

        # FRONT sketch (XZ, local x = X, local y = Z): the cable opening, from the front face into the window
        cz = t + slot_z + slot_h / 2  # center height of the opening
        d = relief_r / sqrt(2)  # each relief circle sits on the corner's diagonal and passes through the corner
        opening = Pos(slot_x, cz) * Rectangle(slot_w, slot_h)
        opening += [Pos(slot_x + sx * (slot_w / 2 - d), cz + sz * (slot_h / 2 - d)) * Circle(relief_r) for sx in (-1, 1) for sz in (-1, 1)]
        guide -= Pos(0, win_front + 0.5, 0) * extrude(Plane.XZ * opening, amount=win_front + 1 - front_y)  # Plane.XZ extrudes to -Y
        # entry flare through the lip: `flare` bigger at the front face, normal size at the lip's inner face
        flare_out = Plane.XZ.offset(-front_y) * Pos(slot_x, cz) * Rectangle(slot_w + 2 * flare, slot_h + 2 * flare)
        flare_in = Plane.XZ.offset(-front_y-flare_l) * Pos(slot_x, cz) * Rectangle(slot_w, slot_h)
        guide -= loft([flare_out, flare_in])

        # the legs start at the board's top face
        guide += [Pos(x, 0, t) * SplitSnapLeg(board_t=t) for x in (-hole_pitch / 2, hole_pitch / 2)]

        bb = guide.bounding_box()  # for keepout(), in this part's own coordinates
        self._box_center, self._box_size = tuple(bb.center()), tuple(bb.size)  # plain numbers: see keepout()

        # 3. Hand over (applies rotation / align / mode)
        super().__init__(part=guide, rotation=rotation, align=align, mode=mode)

        # 4. Identity, parameters, mating points
        self.label, self.color = "ffc guide", Color("steelblue")
        self.p = SimpleNamespace(
            board_t=board_t, hole_pitch=hole_pitch, edge_y=edge_y,
            width=width, back_y=back_y, chamfers=chamfers, notch=notch, window=window, window_chamfers=window_chamfers,
            height=height, lip_t=lip_t, lip_gap=lip_gap, hook=hook, hook_h=hook_h, hook_play=hook_play, pocket_h=pocket_h,
            slot=slot, slot_x=slot_x, relief_r=relief_r, flare=flare,
        )  # fmt: skip
        RigidJoint("pcb", self, Location())

    # 5. Geometry for OTHER parts: always `self.location * <local geometry>`
    def keepout(self, gap: float = 0.5) -> Part:
        """This part's bounding block grown by `gap`: subtract it to make room for the guide.

        (The box is stored as plain tuples. Moving a part copies its attributes, and a
        bounding_box() object can't be copied: `MOUNT * guide` crashed with it.)
        """
        sx, sy, sz = self._box_size
        block = Pos(*self._box_center) * Box(sx + 2 * gap, sy + 2 * gap, sz + 2 * gap)
        return self.location * block


# %% Reference: runs only when you run THIS file. Loads once per console
if __name__ == "__main__":
    REPO = Path(__file__).resolve().parents[3]  # ...\ReThink_keyboard
    if "pcb_ref" not in globals():  # already loaded in this console? skip it. (Changed this cell? del pcb_ref)
        pcb_raw = import_step(REPO / "circuit" / "ReThink_adapter" / "ReThink_adapter.step")
        v3_raw = import_step(REPO / "3D-models" / "ReThink_adapter" / "Connector_guideV3.step")

        # MOUNT = where the guide's origin is on the PCB, measured, not typed
        board = next(c for c in pcb_raw.children if c.label == "ReThink_adapter_PCB")
        conn = next(c for c in pcb_raw.children if c.label.startswith("XF3M_1_1415"))
        holes = board.faces().sort_by(Axis.Z).first.inner_wires()  # holes = inner loops of the bottom face
        holes = holes.filter_by(lambda w: abs(w.bounding_box().size.X - 2.2) < 0.01)  # the 4 Ø2.2 ones
        near = sorted(holes, key=lambda w: (w.bounding_box().center() - conn.bounding_box().center()).length)[:2]
        c1, c2 = sorted((w.bounding_box().center() for w in near), key=lambda v: v.X)  # left, right
        MOUNT = Pos((c1 + c2) / 2)  # (47, -40, 0)

        TO_GUIDE = MOUNT.inverse()  # moves things so that MOUNT lands on the origin
        pcb_ref = TO_GUIDE * pcb_raw  # ~3 s: copies the whole board once
        v3_ref = TO_GUIDE * Rot(X=90) * v3_raw  # the Fusion export is Y-up
        print("MOUNT", MOUNT.position, "| hole pitch", (c2 - c1).length, "| board", board.bounding_box().size.Z)


# %% Preview: the new guide at the origin, the board and V3 (ghost) moved to it
if __name__ == "__main__":
    from ocp_vscode import show

    guide = FfcGuide()
    show(pcb_ref, v3_ref, guide, names=["pcb", "guide V3", "guide"], alphas=[1, 0.3, 1], render_joints=True)


# %% Check: what does the guide touch on the board?
if __name__ == "__main__":
    # On the UNMOVED board: its children have real coordinates there (pcb_ref's children don't,
    # they stay relative to their parent). So: put the guide where it goes, MOUNT * guide.
    placed = MOUNT * guide
    hits = {}
    for part in pcb_raw.children:
        # cheap test first. intersects(), NOT overlaps(): overlaps() is False when one box is
        # completely INSIDE the other, and the connector's box is inside the guide's.
        if part.bounding_box().intersects(placed.bounding_box()):
            common = part & placed
            if common and common.volume > 1e-6:
                hits[part.label] = hits.get(part.label, 0) + round(common.volume, 3)
    print("collisions:", hits or "none")

# %%
