"""Activity diagrams for the Smart Rail Journey Assistant SRS.
Swimlanes are the ACTORS only (user / registered user and Train Manager).
There is no system lane: system checks are drawn as decisions with guards,
and system responses are written as what the actor sees.
Run: python3 make_activity.py   (writes uc01.pdf ... uc06.pdf next to this file)
"""
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon, Circle

plt.rcParams["font.family"] = "serif"
FS = 7.6
LINE = "#2b2b2b"
HEAD_H = 0.38
DS = 0.17  # decision half-diagonal


class Diagram:
    def __init__(self, name, lanes, H):
        """lanes: list of (title, width, fill, headfill)"""
        self.name, self.lanes, self.H = name, lanes, H
        self.W = sum(l[1] for l in lanes)
        self.fig = plt.figure(figsize=(self.W, H))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, self.W)
        self.ax.set_ylim(H, 0)
        self.ax.axis("off")
        self.nodes = {}
        x = 0
        for title, w, fill, head in lanes:
            self.ax.add_patch(Rectangle((x, 0), w, H, fc=fill, ec=LINE, lw=0.9, zorder=0))
            self.ax.add_patch(Rectangle((x, 0), w, HEAD_H, fc=head, ec=LINE, lw=0.9, zorder=1))
            self.ax.text(x + w / 2, HEAD_H / 2, title, ha="center", va="center",
                         fontsize=FS + 1, fontweight="bold", zorder=3)
            x += w

    # ---- nodes -------------------------------------------------------
    def _reg(self, n, x, y, w, h):
        self.nodes[n] = dict(x=x, y=y, w=w, h=h)

    def start(self, n, x, y):
        self._reg(n, x, y, 0.2, 0.2)
        self.ax.add_patch(Circle((x, y), 0.1, fc="black", ec="black", zorder=3))

    def end(self, n, x, y):
        self._reg(n, x, y, 0.26, 0.26)
        self.ax.add_patch(Circle((x, y), 0.13, fc="white", ec="black", lw=1, zorder=3))
        self.ax.add_patch(Circle((x, y), 0.085, fc="black", ec="black", zorder=4))

    def diamond(self, n, x, y):
        self._reg(n, x, y, 2 * DS, 2 * DS)
        self.ax.add_patch(Polygon([(x, y - DS), (x + DS, y), (x, y + DS), (x - DS, y)],
                                  closed=True, fc="white", ec="black", lw=1.6, zorder=3))

    def act(self, n, x, y, text, w=1.7):
        cpl = max(8, int((w - 0.16) / 0.066))
        lines = textwrap.wrap(text, cpl)
        h = max(0.42, 0.15 * len(lines) + 0.2)
        self._reg(n, x, y, w, h)
        self.ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                         boxstyle="round,pad=0,rounding_size=0.07",
                                         fc="#f6f6f6", ec="black", lw=0.9, zorder=3))
        self.ax.text(x, y, "\n".join(lines), ha="center", va="center",
                     fontsize=FS, linespacing=1.25, zorder=4)

    # ---- anchors -----------------------------------------------------
    def t(self, n):
        d = self.nodes[n]; return (d["x"], d["y"] - d["h"] / 2)

    def b(self, n):
        d = self.nodes[n]; return (d["x"], d["y"] + d["h"] / 2)

    def l(self, n):
        d = self.nodes[n]; return (d["x"] - d["w"] / 2, d["y"])

    def r(self, n):
        d = self.nodes[n]; return (d["x"] + d["w"] / 2, d["y"])

    # ---- edges -------------------------------------------------------
    def edge(self, pts, label=None, lx=0.0, ly=0.0, ha="left", va="bottom", arrow=True):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        if arrow:
            if len(pts) > 2:
                self.ax.plot(xs[:-1], ys[:-1], color=LINE, lw=0.8, zorder=2)
            self.ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=2,
                             arrowprops=dict(arrowstyle="-|>", color=LINE, lw=0.8,
                                             shrinkA=0, shrinkB=0, mutation_scale=7))
        else:
            self.ax.plot(xs, ys, color=LINE, lw=0.8, zorder=2)
        if label:
            p = pts[0]
            self.ax.text(p[0] + lx, p[1] + ly, label, fontsize=FS - 1.2, ha=ha, va=va,
                         style="italic", zorder=5)

    def save(self):
        self.fig.savefig(f"{self.name}.pdf", pad_inches=0)
        self.fig.savefig(f"{self.name}.png", dpi=80)
        plt.close(self.fig)


LF, LH = "#fafafa", "#dbe3f0"       # left lane fill / header
RF, RH = "#f1f4f9", "#e6dccb"       # right lane fill / header


def two_lane(name, left, right, H, lw=4.9, rw=3.0):
    return Diagram(name, [(left, lw, LF, LH), (right, rw, RF, RH)], H)


M, XL, XR, TRUNK = 2.45, 0.8, 4.0, 4.72   # main column, left col, right col, loop trunk
TM = lw_c = 6.4                            # centre of the right lane


def loop_trunk(d, side_nodes, merge, y_top):
    """loop-back from side boxes (right column) up a trunk to a merge diamond"""
    lowest = max(side_nodes, key=lambda n: d.nodes[n]["y"])
    for n in side_nodes:
        p = d.r(n)
        d.edge([p, (TRUNK, p[1])], arrow=False)
    d.edge([(TRUNK, d.r(lowest)[1]), (TRUNK, y_top), d.r(merge)])


# ======================================================================
def uc01():
    d = two_lane("uc01", "Guest / Registered user", "Train Manager", 8.35)
    d.start("s", M, 0.8); d.diamond("m1", M, 1.2)
    d.act("a1", M, 1.8, "Enter registration details (FR-100)")
    d.diamond("d1", M, 2.55)
    d.act("s1", XR, 2.55, "See the registration problem (FR-100)", w=1.3)
    d.act("a2", M, 3.35, "See that the account is created (FR-100)")
    d.diamond("m2", M, 4.1)
    d.act("a3", M, 4.7, "Enter email and password (FR-200)")
    d.diamond("d2", M, 5.45)
    d.act("s2", XR, 5.45, "See a generic login failure message", w=1.3)
    d.diamond("d3", M, 6.25)
    d.act("a4", M, 7.0, "See the registered user page (FR-200)")
    d.act("t1", TM, 6.25, "See the Train Manager page (FR-200)", w=2.2)
    d.diamond("m3", M, 7.65); d.end("e", M, 8.05)

    d.edge([d.b("s"), d.t("m1")]); d.edge([d.b("m1"), d.t("a1")]); d.edge([d.b("a1"), d.t("d1")])
    d.edge([d.r("d1"), d.l("s1")], "[invalid]", 0.02, -0.04)
    loop_trunk(d, ["s1"], "m1", 1.2) if False else d.edge([(XR, d.t("s1")[1]), (XR, 1.2), d.r("m1")])
    d.edge([d.b("d1"), d.t("a2")], "[valid]", 0.07, 0.04, va="top")
    d.edge([d.b("a2"), d.t("m2")]); d.edge([d.b("m2"), d.t("a3")]); d.edge([d.b("a3"), d.t("d2")])
    d.edge([d.r("d2"), d.l("s2")], "[invalid]", 0.02, -0.04)
    d.edge([(XR, d.t("s2")[1]), (XR, 4.1), d.r("m2")])
    d.edge([d.b("d2"), d.t("d3")], "[valid]", 0.07, 0.04, va="top")
    d.edge([d.b("d3"), d.t("a4")], "[registered user]", 0.07, 0.04, va="top")
    d.edge([d.r("d3"), d.l("t1")], "[Train Manager account]", 0.12, -0.04)
    d.edge([d.b("a4"), d.t("m3")])
    d.edge([d.b("t1"), (TM, 7.65), d.r("m3")])
    d.edge([d.b("m3"), d.t("e")])
    d.save()


def uc02():
    d = two_lane("uc02", "Guest / Registered user", "Train Manager", 9.15)
    d.start("s", M, 0.8); d.diamond("m1", M, 1.2)
    d.act("a1", M, 1.95, "Type the start and destination (registered users also see suggestions) (FR-400, FR-500)", w=1.95)
    d.act("a2", M, 2.85, "Select the stations and press Search (FR-400)")
    d.diamond("d1", M, 3.55)
    d.act("s1", XR, 3.55, "See the station or no-route message (FR-400)", w=1.3)
    d.diamond("d2", M, 4.35)
    d.act("a3", M, 5.1, "See the directions with line changes (FR-600)")
    d.act("a4", M, 5.95, "See the arrival station and the last-stretch option (FR-700, FR-800)", w=1.95)
    d.diamond("d3", M, 6.8)
    d.act("a5", M, 7.55, "See the active notices on the route (FR-900)")
    d.act("t1", TM, 7.55, "Check that a new notice shows on the route (FR-900)", w=2.2)
    d.diamond("m2", M, 8.35); d.end("e", M, 8.7)

    d.edge([d.b("s"), d.t("m1")]); d.edge([d.b("m1"), d.t("a1")]); d.edge([d.b("a1"), d.t("a2")])
    d.edge([d.b("a2"), d.t("d1")])
    d.edge([d.r("d1"), d.l("s1")], "[invalid]", 0.02, -0.04)
    d.edge([(XR, d.t("s1")[1]), (XR, 1.2), d.r("m1")])
    d.edge([d.b("d1"), d.t("d2")], "[valid]", 0.07, 0.04, va="top")
    d.edge([d.r("d2"), (XR, 4.35), (XR, d.b("s1")[1])], "[no route]", 0.02, -0.04)
    d.edge([d.b("d2"), d.t("a3")], "[found]", 0.07, 0.04, va="top")
    d.edge([d.b("a3"), d.t("a4")]); d.edge([d.b("a4"), d.t("d3")])
    d.edge([d.b("d3"), d.t("a5")], "[notices]", 0.07, 0.04, va="top")
    d.edge([d.l("d3"), (0.5, 6.8), (0.5, 8.35), d.l("m2")], "[none]", -0.03, -0.04, ha="right")
    d.edge([d.r("a5"), d.l("t1")])
    d.edge([d.b("t1"), (TM, 8.35), d.r("m2")])
    d.edge([d.b("m2"), d.t("e")])
    d.save()


def uc03():
    d = two_lane("uc03", "Registered user", "Train Manager", 9.2)
    d.start("s", M, 0.7); d.diamond("m1", M, 1.1)
    d.act("a1", M, 1.7, "Ask a journey question, or reply to a follow-up (FR-1000)")
    d.diamond("d1", M, 2.4)
    d.act("s0", XL, 2.4, "See a message and the manual planner option (UC-02)", w=1.4)
    d.diamond("d2", M, 3.15)
    d.act("s1", XR, 3.15, "See the fixed off-topic reply (FR-1000)", w=1.3)
    d.diamond("d3", M, 3.9)
    d.act("s2", XR, 4.28, "See a follow-up question or a request to rephrase (FR-1100)", w=1.3)
    d.diamond("d4", M, 4.65)
    d.act("a2", M, 5.35, "See the answer from the route engine result (NFR-008)")
    d.act("a3", M, 6.15, "Flag the answer as wrong or unhelpful (FR-1900)")
    d.act("t1", TM, 6.15, "Open the flagged answers (FR-2000)", w=2.2)
    d.act("t2", TM, 6.95, "Mark each flag as fixed or no action (FR-2000)", w=2.2)
    d.act("t3", TM, 7.8, "Update the station names and spelling variants (FR-2100)", w=2.2)
    d.diamond("m2", M, 8.45); d.end("e", M, 8.8)

    d.edge([d.b("s"), d.t("m1")]); d.edge([d.b("m1"), d.t("a1")]); d.edge([d.b("a1"), d.t("d1")])
    d.edge([d.l("d1"), d.r("s0")], "[unavailable]", -0.02, -0.04, ha="right")
    d.edge([d.b("d1"), d.t("d2")], "[available]", 0.07, 0.04, va="top")
    d.edge([d.r("d2"), d.l("s1")], "[off-topic]", 0.02, -0.04)
    d.edge([d.b("d2"), d.t("d3")], "[on-topic]", 0.07, 0.04, va="top")
    d.edge([d.r("d3"), d.l("s2")[:1] + (3.9,)], "[incomplete]", 0.02, -0.04)
    d.edge([d.b("d3"), d.t("d4")], "[complete]", 0.07, 0.04, va="top")
    d.edge([d.r("d4"), d.l("s2")[:1] + (4.65,)], "[no route]", 0.02, -0.04)
    d.edge([d.b("d4"), d.t("a2")], "[found]", 0.07, 0.04, va="top")
    # loop-back trunk for off-topic / follow-up
    p1, p2 = d.r("s1"), d.r("s2")
    d.edge([p1, (TRUNK, p1[1])], arrow=False); d.edge([p2, (TRUNK, p2[1])], arrow=False)
    d.edge([(TRUNK, p2[1]), (TRUNK, 1.1), d.r("m1")])
    d.edge([d.b("a2"), d.t("a3")])
    d.edge([d.r("a3"), d.l("t1")])
    d.edge([d.b("t1"), d.t("t2")]); d.edge([d.b("t2"), d.t("t3")])
    d.edge([d.b("t3"), (TM, 8.45), d.r("m2")])
    d.edge([d.b("s0"), (XL, 8.45), d.l("m2")])
    d.edge([d.b("m2"), d.t("e")])
    d.save()


def uc04():
    lanes = [("Registered user", 4.9, LF, LH)]
    d = Diagram("uc04", lanes, 8.5)
    d.start("s", M, 0.8)
    d.act("a1", M, 1.45, "Save a route result as a journey (FR-1200)")
    d.act("a2", M, 2.2, "Open the journey history (FR-1200)")
    d.act("a3", M, 2.95, "See the list of saved journeys (FR-1200)")
    d.act("a4", M, 3.75, "Choose to rename, group or delete a journey (FR-1300)")
    d.diamond("d1", M, 4.5)
    d.act("a5", M, 5.2, "Confirm or cancel the delete (FR-1300)")
    d.diamond("d2", M, 5.9)
    d.act("s1", XR, 5.9, "See the journey unchanged (FR-1300)", w=1.3)
    d.diamond("m1", M, 6.55)
    d.act("a6", M, 7.2, "See the updated list (FR-1300)")
    d.diamond("m2", M, 7.8); d.end("e", M, 8.1)

    d.edge([d.b("s"), d.t("a1")]); d.edge([d.b("a1"), d.t("a2")]); d.edge([d.b("a2"), d.t("a3")])
    d.edge([d.b("a3"), d.t("a4")]); d.edge([d.b("a4"), d.t("d1")])
    d.edge([d.b("d1"), d.t("a5")], "[delete]", 0.07, 0.04, va="top")
    d.edge([d.l("d1"), (XL, 4.5), (XL, 6.55), d.l("m1")], "[rename or group]", -0.03, -0.04, ha="right") if False else \
        d.edge([d.l("d1"), (XL, 4.5), (XL, 6.55), d.l("m1")], "[rename or group]", 0.0, -0.04, ha="right")
    d.edge([d.b("a5"), d.t("d2")])
    d.edge([d.r("d2"), d.l("s1")], "[cancelled]", 0.02, -0.04)
    d.edge([d.b("d2"), d.t("m1")], "[confirmed]", 0.07, 0.04, va="top")
    d.edge([d.b("m1"), d.t("a6")]); d.edge([d.b("a6"), d.t("m2")])
    d.edge([d.b("s1"), (XR, 7.8), d.r("m2")])
    d.edge([d.b("m2"), d.t("e")])
    d.save()


def uc05():
    d = two_lane("uc05", "Train Manager", "Guest / Registered user", 7.9)
    d.start("s", M, 0.75)
    d.act("a1", M, 1.4, "Open the notices list (FR-1400)")
    d.diamond("m1", M, 2.1)
    d.act("a2", M, 2.8, "Enter the notice and status, or select a notice to delete (FR-1400)", w=1.95)
    d.diamond("d1", M, 3.5)
    d.act("s1", XR, 3.64, "See that the entry is rejected (a required field is missing)", w=1.3)
    d.diamond("d2", M, 4.4)
    d.act("s2", XR, 4.58, "Confirm the delete, then the notice is removed (FR-1400)", w=1.3)
    d.act("a3", M, 5.2, "Save the notice (FR-1400)")
    d.diamond("m3", M, 5.95)
    d.act("u1", TM, 6.55, "See the active notice in the route result (FR-900)", w=2.2)
    d.end("e", M, 7.45)

    d.edge([d.b("s"), d.t("a1")]); d.edge([d.b("a1"), d.t("m1")]); d.edge([d.b("m1"), d.t("a2")])
    d.edge([d.b("a2"), d.t("d1")])
    d.edge([d.r("d1"), d.l("s1")[:1] + (3.5,)], "[missing field]", 0.02, -0.04)
    d.edge([(XR, d.t("s1")[1]), (XR, 2.1), d.r("m1")])
    d.edge([d.b("d1"), d.t("d2")], "[complete]", 0.07, 0.04, va="top")
    d.edge([d.r("d2"), d.l("s2")[:1] + (4.4,)], "[delete]", 0.02, -0.04)
    d.edge([d.b("d2"), d.t("a3")], "[save]", 0.07, 0.04, va="top")
    d.edge([d.b("a3"), d.t("m3")])
    d.edge([d.b("s2"), (XR, 5.95), d.r("m3")])
    d.edge([d.b("m3"), (M, 6.55), d.l("u1")])
    d.edge([d.b("u1"), (TM, 7.45), d.r("e")])
    d.save()


def uc06():
    d = two_lane("uc06", "Guest / Registered user", "Train Manager", 6.9)
    d.start("s", M, 0.75)
    d.act("a1", M, 1.4, "Open a station (FR-1600)")
    d.act("a2", M, 2.15, "See the notes, newest first, or an empty message (FR-1600)", w=1.95)
    d.diamond("m1", M, 2.85)
    d.act("a3", M, 3.5, "Write a note (registered user, FR-1500)")
    d.diamond("d1", M, 4.25)
    d.act("s1", XR, 4.25, "See that the note is rejected (empty or too long) (FR-1500)", w=1.3)
    d.act("a4", M, 5.05, "See the note posted, with the disclaimer (FR-1500)", w=1.95)
    d.act("t1", TM, 5.05, "Select and remove an inappropriate note (FR-1800)", w=2.2)
    d.end("e", M, 6.35)

    d.edge([d.b("s"), d.t("a1")]); d.edge([d.b("a1"), d.t("a2")]); d.edge([d.b("a2"), d.t("m1")])
    d.edge([d.b("m1"), d.t("a3")]); d.edge([d.b("a3"), d.t("d1")])
    d.edge([d.r("d1"), d.l("s1")], "[invalid]", 0.02, -0.04)
    d.edge([(XR, d.t("s1")[1]), (XR, 2.85), d.r("m1")])
    d.edge([d.b("d1"), d.t("a4")], "[valid]", 0.07, 0.04, va="top")
    d.edge([d.r("a4"), d.l("t1")])
    d.edge([d.b("t1"), (TM, 6.35), d.r("e")])
    d.save()


if __name__ == "__main__":
    for f in (uc01, uc02, uc03, uc04, uc05, uc06):
        f()
    print("done")
