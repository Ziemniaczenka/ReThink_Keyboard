"""A tool for the snap fits' sockets that open up (beta 90): opens each one gently before its first pin (user, Dec 27, 2026).

Optional since SnapShroom 1.1 (Dec 30, 2026), whose sockets survive a straight push. For cases printed with 1.0's: there the
first pin could crush an arm; opened with the tool first none broke (0 of 6 against 5 of 10, SnapShroom's strips 83 and 84).
Like a set of taps: end 1 in and out, then end 2 in and out, then the real pin.

    End 1   a slim wedge without a head: bends the arms half the way, breaks them off their posts (1.0: off the wall)
    End 2   the pin itself, for the first click

Hold it with its wide side along the way the arms bend. SnapShroom has the same body as a test tool (`SnapTestTool` in its
tools/), not in its release: when it gets there, take it from there.
"""

# %% Setup
from build123d import *
from snapshroom import SnapPin, lying_bed

STEM = (6.4, 14.0)  # width, length: reaches into a bar's pocket
HANDLE = (14.0, 26.0)  # width, length
HIGH = 4.6
WEDGE_TIP = 1.0  # radius at the wedge's end: its flat side is as far off its axis, so it lies on the bed all along
HALF = 0.5  # end 1 bends the arms this part of the way


# %% The tool
# The tool: as printed, lying along X. Joints "1" and "2" sit in a socket as a pin does
class SocketTool(BasePartObject):
    def __init__(self, size: str = "M", rotation: RotationLike = (0, 0, 0), align=None, mode: Mode = Mode.ADD):
        pin = SnapPin(size, mode=Mode.PRIVATE)
        p, tip = pin.p, pin.p.profile().z_tip
        teeth = p.neck_d / 2 + p.tooth_gap - p.preload90  # the teeth's distance from the axis, without a pin
        r = teeth + HALF * (p.head_r - teeth)
        outline = Polygon((0, 0), (r, 0), (r, p.neck_z), (WEDGE_TIP, tip - 0.2), (WEDGE_TIP - 0.2, tip), (0, tip), align=None)
        wedge = revolve(Plane.XZ * outline, Axis.Z)
        end = HANDLE[1] / 2 + STEM[1]
        grip = chamfer(Rectangle(HANDLE[1], HANDLE[0]).vertices(), (HANDLE[0] - STEM[0]) / 2 - 0.01)
        body = extrude(grip + Rectangle(2 * end, STEM[0]), amount=HIGH)
        planes = {}
        for number, side, shape, flat in ((1, -1, wedge, -WEDGE_TIP), (2, 1, pin, lying_bed(p))):
            planes[number] = Plane((side * end, 0, -flat), x_dir=(0, side, 0), z_dir=(side, 0, 0))
            body += planes[number].location * (Part() + (shape & Pos(0, flat + 50, 0) * Box(100, 100, 100)))
            body -= extrude(Pos(side * (HANDLE[1] / 2 - 5), 0, HIGH) * Text(str(number), 6, font_style=FontStyle.BOLD), amount=-0.4)
        super().__init__(part=body, rotation=rotation, align=align, mode=mode)
        self.label = "socket_tool"
        for number, plane in planes.items():
            RigidJoint(str(number), self, plane.location)

    def seated(self, end: int, socket: Location) -> Part:
        """The tool with one end all the way in a socket (`socket`: where its pin goes, as in Case.snaps)."""
        return socket * self.joints[str(end)].relative_location.inverse() * Part(self.wrapped)


# %% Preview
# Preview: the tool as it prints
if __name__ == "__main__":
    from ocp_vscode import show

    show(SocketTool())
