"""
12-pin FFC Cable guide, based on one component template.

Snap fit into Adapter board, 
ensures aligment of 12-pin tabbed connector inside 14-pin socket. 

"""

# %% Setup
from types import SimpleNamespace
from pathlib import Path

from build123d import *

# %% Reference
REF = Path(__file__).resolve().parent.parent.parent.parent / "circuit/ReThink_adapter"
# print(REF)
step_file = REF / "ReThink_adapter.step"
pcb_reference = Rotation(0,0,0) * import_step(step_file)  # returns a Compound

REF = Path(__file__).resolve().parent.parent.parent / "ReThink_adapter"
print(REF)
step_file = REF / "Connector_guideV3.step"
guide_reference = Rotation(90,0,0) * import_step(step_file)  # returns a Compound

# %% The component
class ffc_guide(BasePartObject):
    """TODO: what it is, in one line.

    Origin:  center of the bottom face                       TODO: say where yours is
    Joints:  "base" bottom center, Z up · "top" top center   TODO
    Helpers: holes(depth) · keepout(gap)                     TODO
    """

    def __init__(
        self,
        length: float = 30.0,  # TODO: your parameters (mm), defaults that make a sensible part
        width: float = 20.0,
        height: float = 10.0,
        hole_d: float = 3.4,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
    ):
        # 1. Validate: fail early, say what's wrong
        if hole_d >= min(length, width):
            raise ValueError(f"hole_d {hole_d} doesn't fit in {length} x {width}")

        # 2. Geometry at the origin, algebra mode
        body = Box(length, width, height, align=(Align.CENTER, Align.CENTER, Align.MIN))
        self._hole_locs = [Pos(-length / 4, 0, 0), Pos(length / 4, 0, 0)]  # local, reused by holes()
        body -= [loc * Cylinder(hole_d / 2, height, align=(Align.CENTER, Align.CENTER, Align.MIN)) for loc in self._hole_locs]

        # 3. Hand over (applies rotation / align / mode)
        super().__init__(part=body, rotation=rotation, align=align, mode=mode)

        # 4. Identity, parameters, mating points
        self.label, self.color = "my part", Color("steelblue")
        self.p = SimpleNamespace(length=length, width=width, height=height, hole_d=hole_d)  # part.p.height
        RigidJoint("base", self, Location())
        RigidJoint("top", self, Location((0, 0, height)))

    # 5. Geometry for OTHER parts: always `self.location * <local geometry>`
    def holes(self, depth: float = 10.0) -> list[Part]:
        """Cutters below the holes, going down `depth` mm: subtract from the part underneath."""
        tools = [loc * Cylinder(self.p.hole_d / 2, depth, align=(Align.CENTER, Align.CENTER, Align.MAX)) for loc in self._hole_locs]
        return [self.location * t for t in tools]

    def keepout(self, gap: float = 0.5) -> Part:
        """This part's block grown by `gap`: subtract it to make room for the part."""
        p = self.p
        block = Pos(0, 0, p.height / 2) * Box(p.length + 2 * gap, p.width + 2 * gap, p.height + 2 * gap)
        return self.location * block


# %% Preview: runs in the console and as a script, NOT when another file imports this one
if __name__ == "__main__":
    from ocp_vscode import show

    show(pcb_reference, guide_reference, ffc_guide(), render_joints=True)

# %%
