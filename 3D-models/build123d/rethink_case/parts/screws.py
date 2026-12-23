"""Screws: the screw itself (to show and check) and its negative body (the hole in the case).

A screw is modeled in its own frame: Z along the shank, the head's bearing face at z = 0, the shank up to
z = length, the head below. Put it in from below with a Location whose Z points up.

    negative()  the shank's clearance hole up to the tip, and the head's pocket from the bearing face
                down `depth` mm: through the case's underside, so the head sinks in and the driver reaches it

The prototype case (Fusion, T420): M2 x 5 from below into the keyboard's posts, a Ø2.5 hole through a 3 mm
boss, a Ø5 pocket 1.75 deep for the head (pan head ISO 7045: Ø4, 1.6 high).
"""

from dataclasses import dataclass

from build123d import Align, Cylinder, Part, Pos

UP_FROM_BASE = (Align.CENTER, Align.CENTER, Align.MIN)
DOWN_FROM_TOP = (Align.CENTER, Align.CENTER, Align.MAX)


@dataclass(frozen=True)
class Screw:
    name: str
    d: float  # the thread
    length: float  # under the head
    head_d: float
    head_h: float
    hole: float  # the clearance hole for the shank
    head_room: float  # the pocket for the head: its diameter
    sink: float  # how far the pocket reaches past the head: the head sits this far inside the underside
    skin: float = 0.2  # the shank's hole closed over the head's pocket by this much, one layer: the pocket's ceiling is then a
    # plain bridge (its ring round the hole sagged without support), the screw breaks through it (user, Dec 23, 2026)

    def body(self) -> Part:
        """The screw, simplified (no thread, a flat head): to show and to check against."""
        shank = Cylinder(self.d / 2, self.length, align=UP_FROM_BASE)
        head = Cylinder(self.head_d / 2, self.head_h, align=DOWN_FROM_TOP)
        return Part((shank + head).clean().wrapped)

    def negative(self, depth: float = 20.0) -> Part:
        """The hole for it: the shank's clearance hole up to the tip, the head's pocket `depth` mm down, `skin` of case between."""
        shank = Pos(0, 0, self.skin) * Cylinder(self.hole / 2, self.length - self.skin, align=UP_FROM_BASE)
        pocket = Cylinder(self.head_room / 2, depth, align=DOWN_FROM_TOP)
        return Part((shank + pocket).wrapped)

    @property
    def under(self) -> float:
        """From the bearing face down to the case's underside: the head and the sink."""
        return self.head_h + self.sink


M2X5 = Screw("M2 x 5, pan head (ISO 7045)", d=2.0, length=5.0, head_d=4.0, head_h=1.6, hole=2.5, head_room=5.0, sink=0.15)


@dataclass(frozen=True)
class HeatSetInsert:
    """A heat-set insert, pressed in with a soldering iron, flush with the case's face. Its own frame: the top face
    at z = 0, Z up, the insert below it.

        negative()  the hole: `hole` wide (the guide goes in by hand, the knurls melt into the wall), as deep as the
                    insert (user, Dec 22: it stops on the hole's floor flush with the face: the screw reaches only 1 mm
                    in; `below` deeper till then, 0.6), and `above` mm up out of the face
    """

    name: str
    thread: float
    outer: float  # D: over the knurls
    guide: float  # d: the smooth end that goes in first
    length: float  # L
    hole: float  # the hole's diameter, as modeled (PETG prints holes a little smaller): the insert coupon picks it
    below: float = 0.0  # the hole this much deeper than the insert

    def body(self) -> Part:
        """The insert, simplified (a tube as wide as its knurls)."""
        return Part((Cylinder(self.outer / 2, self.length, align=DOWN_FROM_TOP) - Cylinder(self.thread / 2, self.length, align=DOWN_FROM_TOP)).wrapped)

    def negative(self, above: float = 0.0) -> Part:
        hole = Cylinder(self.hole / 2, self.depth, align=DOWN_FROM_TOP)
        return Part((hole + Cylinder(self.hole / 2, above, align=UP_FROM_BASE)).clean().wrapped) if above > 0 else hole

    @property
    def depth(self) -> float:
        """The hole's depth from the top face."""
        return self.length + self.below


# The user's inserts (Dec 21, 2026): M2, D 3.5, d 3.0, L 3 or 4. The hole: 3.2 till the insert coupon says otherwise
# (features/inserts.py: 3.0 to 3.4 to try)
M2_INSERT_3 = HeatSetInsert("M2 x 3 heat-set insert (D 3.5, d 3.0)", thread=2.0, outer=3.5, guide=3.0, length=3.0, hole=3.2)
M2_INSERT_4 = HeatSetInsert("M2 x 4 heat-set insert (D 3.5, d 3.0)", thread=2.0, outer=3.5, guide=3.0, length=4.0, hole=3.2)


# %% Preview: the screw and its negative (see-through)
if __name__ == "__main__":
    from ocp_vscode import show

    show(M2X5.body(), Pos(8, 0, 0) * M2X5.body(), Pos(8, 0, 0) * M2X5.negative(depth=M2X5.under),
         names=["M2 x 5", "M2 x 5 ", "its negative"], alphas=[1, 1, 0.3])  # fmt: skip
