"""The four diagrams of tikz-figures.tex redrawn for A4 print (same boxes and arrows, Vietnamese labels) -> Figures/so-do-*.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

OUT = Path(__file__).resolve().parent.parent / "Figures"
plt.rcParams["font.family"] = "Liberation Serif"
C = dict(inp=("#fde8ea", "#a3283a"), ai=("#ebe3f9", "#6a3fa8"), see=("#dcf1fa", "#2a7ba3"), plan=("#fdf3cf", "#a8761a"),
         safe=("#ddf3e3", "#2b8045"), rob=("#fde6d3", "#b8591f"), fb=("#eceff4", "#56607a"))
W, H = 1.42, 0.56


class Sheet:
    def __init__(self, cols, rows, right=0.0, left=0.0, top=0.0):
        self.x0, self.x1, self.y1, self.y0 = -left - 0.75, (cols - 1) * 1.8 + 0.75 + right, 0.36 + top, -(rows - 1) * 0.95 - 0.36
        w = 15.9 / 2.54
        self.fig = plt.figure(figsize=(w, w * (self.y1 - self.y0) / (self.x1 - self.x0)))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(self.x0, self.x1), self.ax.set_ylim(self.y0, self.y1), self.ax.axis("off")
        self.at = {}

    def box(self, name, col, row, text, kind, diamond=False):
        x, y = col * 1.8, -row * 0.95
        fill, edge = C[kind]
        if diamond:
            self.ax.add_patch(Polygon([(x - 0.75, y), (x, y + 0.36), (x + 0.75, y), (x, y - 0.36)], fc=fill, ec=edge, lw=1.1))
        else:
            self.ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0,rounding_size=0.05", fc=fill, ec=edge, lw=1.1))
        self.ax.text(x, y, text, ha="center", va="center", fontsize=9 if diamond else 10, linespacing=1.05)
        self.at[name] = (x, y, 0.75 if diamond else W / 2, 0.36 if diamond else H / 2)

    def side(self, name, s):
        x, y, w, h = self.at[name]
        return {"l": (x - w, y), "r": (x + w, y), "t": (x, y + h), "b": (x, y - h)}[s]

    def go(self, a, sa, b, sb, via=(), label=None, color="#444"):
        pts = [self.side(a, sa), *via, self.side(b, sb)]
        if not via and abs(pts[0][0] - pts[1][0]) > 0.01 and abs(pts[0][1] - pts[1][1]) > 0.01:     # an elbow
            (xa, ya), (xb, yb) = pts
            pts = [pts[0], ((xa + xb) / 2, ya), ((xa + xb) / 2, yb), pts[1]] if sa in "lr" and sb in "lr" else [pts[0], (xb, ya) if sa in "lr" else (xa, yb), pts[1]]
        self.ax.plot(*zip(*pts[:-1]), color=color, lw=1.1, solid_joinstyle="round")
        self.ax.annotate("", pts[-1], pts[-2], arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, shrinkA=0, shrinkB=0, mutation_scale=9))
        if label:
            (xa, ya), (xb, yb) = pts[0], pts[1]
            flat = abs(ya - yb) < 0.01
            self.ax.text((xa + xb) / 2 + (0 if flat else 0.06), (ya + yb) / 2 + (0.03 if flat else 0), label, fontsize=9, color=color, ha="center" if flat else "left", va="bottom" if flat else "center")

    def save(self, name):
        self.fig.savefig(OUT / name, dpi=300, facecolor="white")
        plt.close(self.fig)


s = Sheet(4, 4, left=0.2, top=0.2)
s.box("lang", 0, 0, "Câu lệnh của\nngười dùng", "inp"), s.box("cam", 0, 1, "Camera RGB-D", "inp")
s.box("vla", 1, 0, "VLA / VLM", "ai"), s.box("see", 1, 1, "Nhận diện vật", "see")
s.box("plan", 2, 0, "Hành động\ncó cấu trúc", "ai"), s.box("ik", 3, 0, "Động học\nngược", "plan")
s.box("move", 3, 2, "Lập kế hoạch\nchuyển động", "plan"), s.box("safe", 2, 2, "Kiểm tra\nan toàn", "safe")
s.box("arm", 1, 2, "Cánh tay\n6 bậc tự do", "rob"), s.box("hand", 1, 3, "Tay kẹp", "rob"), s.box("fb", 0, 2, "Phản hồi bằng ảnh\nvà trạng thái", "fb")
s.go("lang", "r", "vla", "l"), s.go("cam", "r", "see", "l"), s.go("vla", "r", "plan", "l"), s.go("see", "r", "plan", "b")
s.go("plan", "r", "ik", "l"), s.go("ik", "b", "move", "t"), s.go("move", "l", "safe", "r"), s.go("safe", "l", "arm", "r"), s.go("safe", "b", "hand", "r")
s.go("arm", "l", "fb", "r"), s.go("hand", "l", "fb", "b")
s.go("fb", "l", "vla", "t", via=[(-0.85, -1.9), (-0.85, 0.45), (1.8, 0.45)])
s.save("so-do-kien-truc.png")

s = Sheet(4, 4)
for k, (a, b) in enumerate((("Câu lệnh", "Bộ mã hóa\nngôn ngữ"), ("Chuỗi ảnh\ncamera", "Bộ mã hóa\nhình ảnh"), ("Trạng thái\nrobot", "Bộ mã hóa\ntrạng thái"))):
    s.box(f"i{k}", k, 0, a, "inp"), s.box(f"e{k}", k, 1, b, "see"), s.go(f"i{k}", "b", f"e{k}", "t")
s.box("fuse", 1, 2, "Ghép các\nđặc trưng", "ai"), s.box("net", 2, 2, "Mạng chính sách\nTransformer", "ai"), s.box("exp", 3, 2, "Khối sinh\nhành động", "rob")
s.box("chunk", 3, 3, "Chuỗi hành động", "rob"), s.box("safe", 2, 3, "Kiểm tra hợp lệ\nvà an toàn", "safe"), s.box("run", 1, 3, "Thực hiện\nhành động", "fb"), s.box("obs", 0, 3, "Quan sát trạng\nthái tiếp theo", "fb")
s.go("e1", "b", "fuse", "t")
s.go("e0", "b", "fuse", "t", via=[(0, -1.43), (1.8, -1.43)]), s.go("e2", "b", "fuse", "t", via=[(3.6, -1.43), (1.8, -1.43)])
s.go("fuse", "r", "net", "l"), s.go("net", "r", "exp", "l"), s.go("exp", "b", "chunk", "t"), s.go("chunk", "l", "safe", "r"), s.go("safe", "l", "run", "r"), s.go("run", "l", "obs", "r")
s.go("obs", "t", "net", "b", via=[(0, -2.375), (3.6, -2.375)])
s.save("so-do-vla.png")

G, R = "#2b8045", "#b3261e"
s = Sheet(4, 4, right=0.2, top=0.2)
s.box("goal", 0, 0, "Mục tiêu", "inp"), s.box("task", 1, 0, "Lập kế hoạch\nnhiệm vụ", "ai"), s.box("skill", 2, 0, "Kỹ năng", "ai"), s.box("move", 3, 0, "Động học ngược,\nlập đường đi", "plan")
s.box("ok", 3, 1, "An toàn và\nvới tới?", "safe", True), s.box("no", 3, 2, "Từ chối hoặc\nsửa lệnh", "plan"), s.box("ctl", 2, 1, "Bộ điều khiển\ntay và kẹp", "rob"), s.box("run", 1, 1, "Robot\nthực hiện", "rob"), s.box("fb", 0, 1, "Phản hồi bằng ảnh\nvà trạng thái", "fb")
s.box("done", 0, 2, "Đã xong\nviệc?", "safe", True), s.box("end", 1, 2, "Hoàn thành", "safe"), s.box("rec", 0, 3, "Cách phục hồi", "fb")
for a, b in (("goal", "task"), ("task", "skill"), ("skill", "move")):
    s.go(a, "r", b, "l")
s.go("move", "b", "ok", "t"), s.go("ok", "l", "ctl", "r", label="Có", color=G), s.go("ok", "b", "no", "t", label="Không", color=R)
s.go("ctl", "l", "run", "r"), s.go("run", "l", "fb", "r"), s.go("fb", "b", "done", "t"), s.go("done", "r", "end", "l", label="Có", color=G), s.go("done", "b", "rec", "t", label="Không", color=R)
s.go("rec", "r", "task", "t", via=[(6.25, -2.85), (6.25, 0.45), (1.8, 0.45)])
s.save("so-do-an-toan.png")

s = Sheet(4, 2)
steps = [("Câu lệnh của\nngười dùng", "inp"), ("VLA / VLM hoặc\nbộ đọc câu lệnh", "ai"), ("Hành động\ncó cấu trúc", "ai"), ("Nhận diện và\nđịnh vị vật", "see"),
         ("Động học ngược,\nlập đường đi", "plan"), ("Kiểm tra\nan toàn", "safe"), ("Bộ điều khiển\ntay và kẹp", "rob"), ("Robot thực hiện,\ncamera phản hồi", "fb")]
for k, (t, kind) in enumerate(steps):
    s.box(k, k if k < 4 else 7 - k, k // 4, t, kind)
    if k:
        s.go(k - 1, "r" if k < 4 else "b" if k == 4 else "l", k, "l" if k < 4 else "t" if k == 4 else "r")
s.save("so-do-luong-xu-ly.png")
