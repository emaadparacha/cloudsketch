"""A small matplotlib-based library for drawing cloud architecture diagrams.

Coordinates are in arbitrary units with y increasing downward, the way
whiteboard and draw.io canvases work.
"""
import xml.etree.ElementTree as ET
from dataclasses import dataclass

import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle

from .catalog import service_name
from .styles import CATEGORIES, FLOWS, INK, LEVEL_ALIASES, LEVELS, MUTED, PROVIDERS, RED


@dataclass
class Box:
    """Anything with a position and size. Its edge midpoints are arrow anchors."""
    x: float
    y: float
    w: float
    h: float

    @property
    def left(self):
        return (self.x, self.y + self.h / 2)

    @property
    def right(self):
        return (self.x + self.w, self.y + self.h / 2)

    @property
    def top(self):
        return (self.x + self.w / 2, self.y)

    @property
    def bottom(self):
        return (self.x + self.w / 2, self.y + self.h)

    @property
    def center(self):
        return (self.x + self.w / 2, self.y + self.h / 2)


@dataclass
class Container(Box):
    title: str = ""
    level: str = "account"


@dataclass
class Block(Box):
    title: str = ""
    subtitle: str = ""
    category: str = "network"
    shape: str = "box"      # "box", "db" or "cloud"
    flag: str = ""          # short text drawn in red under the title


@dataclass
class Arrow:
    points: list
    label: str = ""
    flow: str = "default"
    both: bool = False


def elbow(start, end, via_x):
    """Right-angle route from start to end with its vertical leg at x = via_x."""
    return [start, (via_x, start[1]), (via_x, end[1]), end]


class Diagram:
    """Collects containers, blocks and arrows, then draws them.

    >>> d = Diagram("My architecture")
    >>> vpc = d.container("VPC", 0, 0, 400, 200, level="vpc")
    >>> app = d.block("App", "3 workers", 20, 40, 160, 60, category="compute")
    >>> db = d.block("DB", "PostgreSQL", 240, 30, 140, 90, category="data", shape="db")
    >>> d.arrow(app.right, db.left, label="5432", flow="data")
    >>> d.show()
    """

    def __init__(self, title="", provider=None, legend_labels=None):
        if provider not in PROVIDERS:
            raise ValueError(f"provider must be one of {[p for p in PROVIDERS if p]} or None")
        self.title = title
        self.provider = provider
        self.theme = PROVIDERS[provider]
        self.legend_labels = legend_labels or {}   # override legend text per category
        self.containers, self.blocks, self.arrows = [], [], []
        self.default_width = 22        # figure width in inches; lower it for small diagrams

    # ---- building -----------------------------------------------------
    def container(self, title, x, y, w, h, level="account"):
        level = LEVEL_ALIASES.get(level, level)
        if level not in LEVELS:
            raise ValueError(f"level must be one of {sorted(LEVELS)} or {sorted(LEVEL_ALIASES)}")
        c = Container(x, y, w, h, title, level)
        self.containers.append(c)
        return c

    def frame(self, title, boxes, level="group", pad=30):
        """Container sized to wrap the given blocks and containers, with padding."""
        boxes = list(boxes)
        x0 = min(b.x for b in boxes) - pad
        y0 = min(b.y for b in boxes) - pad
        x1 = max(b.x + b.w for b in boxes) + pad
        y1 = max(b.y + b.h for b in boxes) + pad
        return self.container(title, x0, y0, x1 - x0, y1 - y0, level=level)

    def block(self, title, subtitle="", x=0, y=0, w=190, h=62,
              category="network", shape="box", flag=""):
        if category not in CATEGORIES:
            raise ValueError(f"category must be one of {sorted(CATEGORIES)}")
        if shape not in ("box", "db", "cloud"):
            raise ValueError("shape must be 'box', 'db' or 'cloud'")
        b = Block(x, y, w, h, title, subtitle, category, shape, flag)
        self.blocks.append(b)
        return b

    def arrow(self, *points, label="", flow="default", both=False):
        """Arrow through two or more (x, y) points; pass a list from elbow() too."""
        if len(points) == 1 and isinstance(points[0], list):
            points = points[0]
        if len(points) < 2:
            raise ValueError("an arrow needs at least two points")
        if flow not in FLOWS:
            raise ValueError(f"flow must be one of {sorted(FLOWS)}")
        a = Arrow(list(points), label, flow, both)
        self.arrows.append(a)
        return a

    def service(self, role, x=0, y=0, w=190, h=62, subtitle="", **kwargs):
        """Block named after this diagram's provider, e.g. "kubernetes" -> "GKE" on gcp."""
        title, category = service_name(role, self.provider)
        kwargs.setdefault("category", category)
        return self.block(title, subtitle, x, y, w, h, **kwargs)

    def row(self, items, x, y, w=190, h=62, gap=25, **kwargs):
        """Blocks left to right. Each item is a title, a (title, subtitle) pair, or "role:<name>"."""
        return [self._item(it, x + i * (w + gap), y, w, h, kwargs) for i, it in enumerate(items)]

    def column(self, items, x, y, w=190, h=62, gap=48, **kwargs):
        """Blocks top to bottom. Items as for row()."""
        return [self._item(it, x, y + i * (h + gap), w, h, kwargs) for i, it in enumerate(items)]

    def _item(self, item, x, y, w, h, kwargs):
        title, subtitle = (item, "") if isinstance(item, str) else item
        if title.startswith("role:"):       # a role keeps its catalogue category
            own = {k: v for k, v in kwargs.items() if k != "category"}
            return self.service(title[5:], x, y, w, h, subtitle, **own)
        return self.block(title, subtitle, x, y, w, h, **kwargs)

    def connect(self, a, b, label="", flow="default", both=False, via=None):
        """Arrow from box a to box b, choosing sides and a right-angle route automatically.

        via sets the position of the middle leg (x for sideways routes, y for
        up-and-down routes) when the two boxes are not aligned.
        """
        if b.x >= a.x + a.w:
            start, end, sideways = a.right, b.left, True
        elif b.x + b.w <= a.x:
            start, end, sideways = a.left, b.right, True
        elif b.y >= a.y + a.h:
            start, end, sideways = a.bottom, b.top, False
        else:
            start, end, sideways = a.top, b.bottom, False
        if sideways:
            if abs(start[1] - end[1]) < 0.5:
                points = [start, end]
            else:
                mid = via if via is not None else (start[0] + end[0]) / 2
                points = [start, (mid, start[1]), (mid, end[1]), end]
        else:
            if abs(start[0] - end[0]) < 0.5:
                points = [start, end]
            else:
                mid = via if via is not None else (start[1] + end[1]) / 2
                points = [start, (start[0], mid), (end[0], mid), end]
        return self.arrow(points, label=label, flow=flow, both=both)

    def chain(self, *boxes, flow="default", labels=None):
        """Connect boxes one after another."""
        labels = labels or []
        return [self.connect(a, b, flow=flow, label=labels[i] if i < len(labels) else "")
                for i, (a, b) in enumerate(zip(boxes[:-1], boxes[1:]))]

    def fan(self, source, targets, flow="default", via=None):
        """Connect one box to several, sharing the same middle leg."""
        return [self.connect(source, t, flow=flow, via=via) for t in targets]

    # ---- drawing ------------------------------------------------------
    def _ordered_containers(self):
        """Largest first, so nested containers always sit on top of their parents."""
        return sorted(self.containers, key=lambda c: -(c.w * c.h))

    def _bounds(self):
        boxes = self.containers + self.blocks
        if not boxes:
            return 0, 0, 100, 100
        x0 = min(b.x for b in boxes)
        y0 = min(b.y for b in boxes)
        x1 = max(b.x + b.w for b in boxes)
        y1 = max(b.y + b.h for b in boxes)
        return x0, y0, x1, y1

    def draw(self, width=None, dpi=110):
        """Render the diagram and return the matplotlib Figure."""
        width = width or self.default_width
        x0, y0, x1, y1 = self._bounds()
        top = y0 - (130 if self.title else 40)
        legend_y = y1 + 36
        bottom = legend_y + 60
        fig, ax = plt.subplots(figsize=(width, width * (bottom - top) / (x1 - x0 + 40)), dpi=dpi)

        for c in self._ordered_containers():
            accent = c.level == "account" and self.provider
            ax.add_patch(FancyBboxPatch((c.x, c.y), c.w, c.h, boxstyle="round,pad=0,rounding_size=10",
                                        fc=LEVELS[c.level], ec=self.theme["accent"] if accent else "#9AA5B1",
                                        lw=1.6 if accent else 1, zorder=1))
            ax.text(c.x + 4, c.y - 8, c.title, fontsize=10.5, fontweight="bold", color=MUTED,
                    va="bottom", ha="left", zorder=5)

        for b in self.blocks:
            self._draw_block(ax, b)

        for a in self.arrows:
            self._draw_arrow(ax, a)

        used = [k for k in CATEGORIES if CATEGORIES[k][1] and any(b.category == k for b in self.blocks)]
        for i, key in enumerate(used):
            fill, label = CATEGORIES[key]
            label = self.legend_labels.get(key, label)
            lx = x0 + i * 215
            ax.add_patch(FancyBboxPatch((lx, legend_y), 190, 34, boxstyle="round,pad=0,rounding_size=17",
                                        fc=fill, ec="#7A8794", lw=0.8, zorder=3))
            ax.text(lx + 95, legend_y + 17, label, fontsize=9, ha="center", va="center", color=INK, zorder=6)

        if self.title:
            ax.text(x0, y0 - 80, self.title, fontsize=22, fontweight="bold", color=INK, va="bottom")
            if self.theme["name"]:
                ax.text(x0, y0 - 52, self.theme["name"], fontsize=12, fontweight="bold",
                        color=self.theme["accent"], va="bottom")
        ax.set_xlim(x0 - 20, x1 + 20)
        ax.set_ylim(bottom, top)       # inverted: y grows downward
        ax.set_aspect("equal")
        ax.axis("off")
        fig.tight_layout()
        return fig

    @staticmethod
    def _draw_block(ax, b):
        fill = CATEGORIES[b.category][0]
        cx, cy = b.center
        if b.shape == "cloud":
            for dx, dy, ew, eh in [(-0.25, 0.12, 0.55, 0.75), (0.25, 0.12, 0.55, 0.75),
                                   (0, -0.15, 0.6, 0.8), (0, 0.1, 0.95, 0.7)]:
                ax.add_patch(Ellipse((cx + dx * b.w, cy + dy * b.h), ew * b.w, eh * b.h,
                                     fc=fill, ec="none", zorder=3))
        elif b.shape == "db":
            cap, edge = 26, "#6B7A6A"
            ax.add_patch(Ellipse((cx, b.y + b.h - cap / 2), b.w, cap, fc=fill, ec=edge, lw=1, zorder=3))
            ax.add_patch(Rectangle((b.x, b.y + cap / 2), b.w, b.h - cap, fc=fill, ec="none", zorder=3.5))
            for side in (b.x, b.x + b.w):
                ax.plot([side, side], [b.y + cap / 2, b.y + b.h - cap / 2], color=edge, lw=1, zorder=4)
            ax.add_patch(Ellipse((cx, b.y + cap / 2), b.w, cap, fc=fill, ec=edge, lw=1, zorder=4))
            cy += cap / 3
        else:
            ax.add_patch(FancyBboxPatch((b.x, b.y), b.w, b.h, boxstyle="round,pad=0,rounding_size=8",
                                        fc=fill, ec="#7A8794", lw=0.8, zorder=3))
        second = b.flag or b.subtitle
        if second:
            lines = second.count("\n") + 1
            ax.text(cx, cy - 9 * lines, b.title, fontsize=10, fontweight="bold", color=INK,
                    ha="center", va="center", zorder=6)
            ax.text(cx, cy + 10, second, fontsize=9.5 if b.flag else 9, ha="center", va="center",
                    color=RED if b.flag else MUTED, fontweight="bold" if b.flag else "normal",
                    zorder=6, linespacing=1.4)
        else:
            ax.text(cx, cy, b.title, fontsize=10, color=INK, ha="center", va="center", zorder=6)

    @staticmethod
    def _draw_arrow(ax, a):
        colour = FLOWS[a.flow]
        xs, ys = zip(*a.points)
        ax.plot(xs[:-1], ys[:-1], color=colour, lw=1.6, zorder=7, solid_capstyle="round")
        style = "<|-|>" if a.both and len(a.points) == 2 else "-|>"
        ax.annotate("", xy=a.points[-1], xytext=a.points[-2], zorder=7,
                    arrowprops=dict(arrowstyle=style, color=colour, lw=1.6, shrinkA=0, shrinkB=0))
        if a.label:
            segments = list(zip(a.points[:-1], a.points[1:]))
            (sx, sy), (ex, ey) = max(segments, key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
            ax.text((sx + ex) / 2, (sy + ey) / 2 - 9, a.label, fontsize=9, color=colour,
                    ha="center", va="bottom", zorder=8,
                    bbox=dict(fc="white", ec="none", pad=1.2, alpha=0.85))

    def show(self, **kwargs):
        fig = self.draw(**kwargs)
        plt.show()
        return fig

    def save(self, path, dpi=200, **kwargs):
        fig = self.draw(**kwargs)
        fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        return path

    # ---- draw.io export -------------------------------------------------
    def _attach(self, point, tol=0.5):
        """Find the box whose border the point sits on; return (index, fx, fy) or None."""
        px, py = point
        boxes = self.blocks + self.containers          # blocks win over containers
        for i, b in enumerate(boxes):
            inside_x = b.x - tol <= px <= b.x + b.w + tol
            inside_y = b.y - tol <= py <= b.y + b.h + tol
            on_vertical = inside_y and (abs(px - b.x) <= tol or abs(px - b.x - b.w) <= tol)
            on_horizontal = inside_x and (abs(py - b.y) <= tol or abs(py - b.y - b.h) <= tol)
            if on_vertical or on_horizontal:
                return i, round((px - b.x) / b.w, 4), round((py - b.y) / b.h, 4)
        return None

    def save_drawio(self, path):
        """Write the diagram as an editable draw.io (diagrams.net) file.

        Shapes keep their positions and colours. An arrow whose end sits on the
        edge of a block or container is attached to it, so it follows when the
        shape is moved in draw.io.
        """
        mxfile = ET.Element("mxfile", host="cloudsketch")
        page = ET.SubElement(mxfile, "diagram", name=self.title or "Page-1", id="cloudsketch-1")
        model = ET.SubElement(page, "mxGraphModel", dx="1600", dy="900", grid="1", gridSize="10",
                              guides="1", tooltips="1", connect="1", arrows="1", fold="1", page="0",
                              pageScale="1", math="0", shadow="0")
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", id="0")
        ET.SubElement(root, "mxCell", id="1", parent="0")

        def vertex(cell_id, value, style, x, y, w, h):
            cell = ET.SubElement(root, "mxCell", id=cell_id, value=value, style=style, vertex="1", parent="1")
            ET.SubElement(cell, "mxGeometry", {"x": f"{x:g}", "y": f"{y:g}", "width": f"{w:g}",
                                               "height": f"{h:g}", "as": "geometry"})

        x0, y0, x1, y1 = self._bounds()
        if self.title:
            vertex("title", self.title, "text;html=1;align=left;verticalAlign=middle;fontSize=26;"
                   f"fontStyle=1;fontColor={INK};", x0, y0 - 120, 1100, 40)
            if self.theme["name"]:
                vertex("provider", self.theme["name"], "text;html=1;align=left;verticalAlign=middle;fontSize=14;"
                       f"fontStyle=1;fontColor={self.theme['accent']};", x0, y0 - 78, 400, 24)

        ids = {}
        for c in self._ordered_containers():
            i = self.containers.index(c)
            accent = c.level == "account" and self.provider
            ids[len(self.blocks) + i] = f"c{i}"
            vertex(f"c{i}", c.title,
                   "rounded=1;absoluteArcSize=1;arcSize=20;html=1;whiteSpace=wrap;"
                   f"fillColor={LEVELS[c.level]};strokeColor={self.theme['accent'] if accent else '#9AA5B1'};"
                   f"strokeWidth={2 if accent else 1};fontStyle=1;fontSize=12;fontColor={MUTED};"
                   "align=left;verticalAlign=bottom;labelPosition=center;verticalLabelPosition=top;spacingLeft=4;",
                   c.x, c.y, c.w, c.h)

        for i, b in enumerate(self.blocks):
            ids[i] = f"b{i}"
            fill = CATEGORIES[b.category][0]
            label = f"<b>{_esc(b.title)}</b>" if (b.subtitle or b.flag) else _esc(b.title)
            if b.flag:
                label += f'<br><font color="{RED}"><b>{_esc(b.flag)}</b></font>'
            elif b.subtitle:
                label += '<br><font style="font-size: 10px;">' + _esc(b.subtitle).replace("\n", "<br>") + "</font>"
            common = f"html=1;whiteSpace=wrap;fillColor={fill};fontSize=11;fontColor={INK};"
            if b.shape == "db":
                style = "shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=13;strokeColor=#6B7A6A;" + common
            elif b.shape == "cloud":
                style = "ellipse;shape=cloud;strokeColor=#9AA5B1;" + common
            else:
                style = "rounded=1;absoluteArcSize=1;arcSize=16;strokeColor=#7A8794;" + common
            vertex(f"b{i}", label, style, b.x, b.y, b.w, b.h)

        for i, a in enumerate(self.arrows):
            colour = FLOWS[a.flow]
            style = (f"edgeStyle=none;rounded=0;html=1;strokeColor={colour};strokeWidth=2;endArrow=block;endFill=1;"
                     f"fontSize=11;fontColor={colour};labelBackgroundColor=#FFFFFF;")
            if a.both:
                style += "startArrow=block;startFill=1;"
            attrs = {"id": f"a{i}", "value": a.label, "edge": "1", "parent": "1"}
            start, end = self._attach(a.points[0]), self._attach(a.points[-1])
            if start:
                attrs["source"] = ids[start[0]]
                style += f"exitX={start[1]:g};exitY={start[2]:g};exitDx=0;exitDy=0;"
            if end:
                attrs["target"] = ids[end[0]]
                style += f"entryX={end[1]:g};entryY={end[2]:g};entryDx=0;entryDy=0;"
            cell = ET.SubElement(root, "mxCell", attrs, style=style)
            geo = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
            for name, (px, py) in (("sourcePoint", a.points[0]), ("targetPoint", a.points[-1])):
                ET.SubElement(geo, "mxPoint", {"x": f"{px:g}", "y": f"{py:g}", "as": name})
            if len(a.points) > 2:
                waypoints = ET.SubElement(geo, "Array", {"as": "points"})
                for px, py in a.points[1:-1]:
                    ET.SubElement(waypoints, "mxPoint", x=f"{px:g}", y=f"{py:g}")

        used = [k for k in CATEGORIES if CATEGORIES[k][1] and any(b.category == k for b in self.blocks)]
        for i, key in enumerate(used):
            fill, label = CATEGORIES[key]
            vertex(f"k{i}", self.legend_labels.get(key, label),
                   f"rounded=1;arcSize=50;html=1;whiteSpace=wrap;fillColor={fill};strokeColor=#7A8794;"
                   f"fontSize=11;fontColor={INK};", x0 + i * 215, y1 + 36, 190, 34)

        ET.indent(mxfile)
        ET.ElementTree(mxfile).write(path, encoding="utf-8", xml_declaration=True)
        return path


def _esc(text):
    """Escape text for use inside a draw.io HTML label."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
