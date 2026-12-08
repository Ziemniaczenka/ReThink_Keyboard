"""The three coordinate frames of a case: keyboard, desk and print.

KEYBOARD frame (K): the case is modeled here.
    X  to the right, along the keyboard
    Y  away from the user, towards the rear
    Z  up, out of the keys
    Everything that belongs to the keyboard and the parts under it is built in K: the keyboard
    pocket, the boards, the battery, bars, panels, the front profile. So it is the same at
    every kb_angle, and a coupon printed for one angle is right for all of them.

DESK frame (D): Z up from the desk. The keyboard is tilted by kb_angle, its rear up:
    D = Rot(X=kb_angle) * K
    Only what touches the desk follows D: the floor plane, the legs, the outer bottom.

PRINT frame (P) of the case body: Z up from the bed. The case is turned about X by
print_angle, starting from lying on its bottom like on the desk (0):
    P = Rot(X=-print_angle) * D
    > 0 lifts the front: at print_angle = kb_angle the keyboard plane is level, at 90 the case
        stands on its rear face.
    < 0 lifts the rear: at -90 the case stands on its front face.
    Other printed bodies (panels, bars, trays) have their own print turn: up_in() works for any.

The frames only turn. Where the floor lies and where the bed is, the case and on_bed() decide.

Snap fits need "up" while printing in the model's own coordinates:
    place, beta = mate_location(point, insert, print_up=frames.print_up)
A pin inserted along X gets beta = 0 at every print_angle: the turn is about X.
"""

from dataclasses import dataclass

from build123d import Location, Plane, Pos, Rot, Shape, Vector


def up_in(model_to_world: Location) -> Vector:
    """The world's up (Z) in the model's coordinates, for a model placed by `model_to_world`."""
    return Plane(model_to_world.inverse()).z_dir


def on_bed(shape: Shape, model_to_print: Location) -> Shape:
    """`shape` turned for printing and set on the bed: lowest point at z = 0, centered in X and Y."""
    turned = model_to_print * shape
    bb = turned.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * turned


@dataclass(frozen=True)
class Frames:
    """kb_angle: the keyboard's tilt on the desk, rear up (degrees).
    print_angle: the case body's turn about X for printing (degrees), see the module's docstring.
    """

    kb_angle: float = 0.0
    print_angle: float = 0.0

    def __post_init__(self):
        if not -30 <= self.kb_angle <= 30:
            raise ValueError(f"kb_angle {self.kb_angle} is outside -30..30 degrees")
        if not -90 <= self.print_angle <= 90:
            raise ValueError(f"print_angle {self.print_angle} is outside -90..90 degrees")

    @property
    def kb_to_desk(self) -> Location:
        """Turns a shape from K to D: `frames.kb_to_desk * case` shows the case as it stands on the desk."""
        return Rot(X=self.kb_angle)

    @property
    def desk_to_print(self) -> Location:
        return Rot(X=-self.print_angle)

    @property
    def kb_to_print(self) -> Location:
        """Turns the case body from K to P (no move: on_bed() puts it on the bed)."""
        return self.desk_to_print * self.kb_to_desk

    @property
    def desk_up(self) -> Vector:
        """Up from the desk, in K."""
        return up_in(self.kb_to_desk)

    @property
    def print_up(self) -> Vector:
        """Up from the bed while the case body prints, in K. For snap fits cut into the case body."""
        return up_in(self.kb_to_print)

    def floor_plane(self, origin=(0, 0, 0)) -> Plane:
        """A plane parallel to the desk through `origin` (in K): its z_dir points up from the desk."""
        return Plane(origin, x_dir=(1, 0, 0), z_dir=self.desk_up)
