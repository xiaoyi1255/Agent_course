import logging
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle
from matplotlib.widgets import Slider

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

plt.rcParams.update(
    {"font.sans-serif": ["PingFang SC"], "axes.unicode_minus": False, "figure.dpi": 100}
)


def relu(x: float) -> float:
    return max(0.0, x)


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + float(np.exp(-x)))


np.random.seed(42)
_w = np.random.randn(3) * 0.5
w1_init: float = round(float(_w[0]), 2)
w2_init: float = round(float(_w[1]), 2)
w3_init: float = round(float(_w[2]), 2)
b_init: float = round(float(np.random.randn() * 0.5), 2)


def compute(
    income: float, credit: float, debt: float,
    w1: float, w2: float, w3: float, b_val: float,
) -> tuple[float, float]:
    income_n = income / 100.0
    credit_n = (credit - 300.0) / 650.0
    debt_n = debt / 100.0
    z = w1 * income_n + w2 * credit_n + w3 * debt_n + b_val
    y = relu(z)
    norm = sigmoid(y)
    return y, norm


fig = plt.figure(figsize=(16, 8), facecolor="black")

ax = fig.add_axes((0.04, 0.30, 0.92, 0.68))
ax.set_facecolor("black")

fig.text(0.05, 0.24, "输入特征", fontsize=11, color="white")

ax_income = fig.add_axes((0.06, 0.18, 0.21, 0.03))
ax_income.set_facecolor("black")
income_slider = Slider(ax_income, "收入 (万/年)", 0, 100, valinit=50, valstep=1)
income_slider.label.set_color("white")
income_slider.valtext.set_color("white")

ax_credit = fig.add_axes((0.40, 0.18, 0.21, 0.03))
ax_credit.set_facecolor("black")
credit_slider = Slider(ax_credit, "信用分", 300, 950, valinit=650, valstep=10)
credit_slider.label.set_color("white")
credit_slider.valtext.set_color("white")

ax_debt = fig.add_axes((0.74, 0.18, 0.21, 0.03))
ax_debt.set_facecolor("black")
debt_slider = Slider(ax_debt, "负债率 (%)", 0, 100, valinit=30, valstep=1)
debt_slider.label.set_color("white")
debt_slider.valtext.set_color("white")

fig.text(0.05, 0.13, "权重 & 偏置", fontsize=11, color="white")

ax_w1 = fig.add_axes((0.06, 0.07, 0.15, 0.03))
ax_w1.set_facecolor("black")
w1_slider = Slider(ax_w1, "w₁", -2, 2, valinit=w1_init, valstep=0.05)
w1_slider.label.set_color("white")
w1_slider.valtext.set_color("white")

ax_w2 = fig.add_axes((0.27, 0.07, 0.15, 0.03))
ax_w2.set_facecolor("black")
w2_slider = Slider(ax_w2, "w₂", -2, 2, valinit=w2_init, valstep=0.05)
w2_slider.label.set_color("white")
w2_slider.valtext.set_color("white")

ax_w3 = fig.add_axes((0.48, 0.07, 0.15, 0.03))
ax_w3.set_facecolor("black")
w3_slider = Slider(ax_w3, "w₃", -2, 2, valinit=w3_init, valstep=0.05)
w3_slider.label.set_color("white")
w3_slider.valtext.set_color("white")

ax_b = fig.add_axes((0.76, 0.07, 0.15, 0.03))
ax_b.set_facecolor("black")
b_slider = Slider(ax_b, "b", -2, 2, valinit=b_init, valstep=0.05)
b_slider.label.set_color("white")
b_slider.valtext.set_color("white")


def draw(
    income: float, credit: float, debt: float,
    w1: float, w2: float, w3: float, b_val: float,
) -> None:
    ax.cla()
    ax.set_facecolor("black")
    ax.set_xlim(-0.5, 10.5)
    ax.set_ylim(-0.5, 5.5)
    ax.set_aspect("equal")
    ax.axis("off")

    y, norm = compute(income, credit, debt, w1, w2, w3, b_val)

    nc: tuple[float, float] = (5.0, 2.5)
    nr = 1.4

    inputs = [
        (1.0, 4.3, income, w1),
        (1.0, 2.5, credit, w2),
        (1.0, 0.7, debt, w3),
    ]
    op: tuple[float, float] = (9.2, 2.5)

    for i, (x, y_pos, val, weight) in enumerate(inputs):
        end_x = nc[0] - nr * 0.5
        ax.plot([x, end_x], [y_pos, nc[1]], color="white", lw=1.5, alpha=0.5)
        mid = ((x + end_x) / 2 + 0.3, (y_pos + nc[1]) / 2 + 0.25)
        ax.text(mid[0], mid[1], f"w{i+1}={weight:.2f}",
                fontsize=9, color="white", ha="left")

    arrow_start = (nc[0] + nr * 0.7, nc[1])
    ax.annotate("", xy=op, xytext=arrow_start,
                arrowprops=dict(arrowstyle="->", lw=2, color="white"))

    circle = Circle(nc, nr, facecolor="white", edgecolor="white",
                    alpha=float(norm), lw=2, zorder=3)
    ax.add_patch(circle)

    txt_color = "black" if norm > 0.4 else "white"
    ax.text(nc[0], nc[1] + 0.3, f"y = {y:.2f}",
            ha="center", va="center", fontsize=12, color=txt_color)
    ax.text(nc[0], nc[1] - 0.2, f"sigmoid(y) = {norm:.1%}",
            ha="center", va="center", fontsize=10, color=txt_color)

    for i, (x, y_pos, val, _) in enumerate(inputs):
        ax.text(x, y_pos, f"X{i+1} = {val:.0f}",
                ha="center", va="center", fontsize=11, color="white")

    ax.text(op[0], op[1], f"y = {norm:.0%}",
            ha="center", va="center", fontsize=12, color="white")

    ax.text(5, 5.2, "单个神经元 — 贷款审批决策",
            ha="center", va="center", fontsize=14, color="white")


def update(_val: object = None) -> None:  # noqa: ARG001
    draw(
        float(income_slider.val), float(credit_slider.val), float(debt_slider.val),
        float(w1_slider.val), float(w2_slider.val), float(w3_slider.val),
        float(b_slider.val),
    )
    fig.canvas.draw_idle()


income_slider.on_changed(update)
credit_slider.on_changed(update)
debt_slider.on_changed(update)
w1_slider.on_changed(update)
w2_slider.on_changed(update)
w3_slider.on_changed(update)
b_slider.on_changed(update)

update()
plt.show()
