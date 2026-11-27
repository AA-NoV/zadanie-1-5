
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button
from matplotlib.patches import Circle


# ЦВЕТА

BACKGROUND = "#0b1020"
PANEL = "#151e33"
TEXT = "#e8edf7"
BLUE = "#477bdb"
ORANGE = "#ff9f43"
PINK = "#ed72b7"
GREEN = "#42d6a4"
RED = "#ff5c70"
MUTED = "#8998b5"


# БИНАРНОЕ ДЕРЕВО ПОИСКА

class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def insert(root, value):
    if root is None:
        return Node(value)

    current = root

    while True:
        if value < current.value:
            if current.left is None:
                current.left = Node(value)
                break
            current = current.left

        elif value > current.value:
            if current.right is None:
                current.right = Node(value)
                break
            current = current.right

        else:
            break

    return root


def build_tree(values):
    root = None

    for value in values:
        root = insert(root, value)

    return root


# РАСПОЛОЖЕНИЕ ВЕРШИН

def get_positions(root):
    positions = {}
    edges = {}
    counter = [0]

    def traverse(node, depth):
        if node is None:
            return

        traverse(node.left, depth + 1)

        x = counter[0]
        counter[0] += 1

        positions[node.value] = (x, -depth)

        if node.left:
            edges[(node.value, node.left.value)] = True

        if node.right:
            edges[(node.value, node.right.value)] = True

        traverse(node.right, depth + 1)

    traverse(root, 0)

    return positions, edges


def draw_tree(ax, root, current=None, found=None,
              checked=None, heights=None, bad_nodes=None,
              show_heights=False, title=""):

    ax.clear()
    ax.set_facecolor(PANEL)
    ax.axis("off")
    ax.set_title(title, color=TEXT, fontsize=11, pad=12)

    if root is None:
        ax.text(
            0.5, 0.5, "Дерево пустое",
            color=MUTED, ha="center",
            transform=ax.transAxes
        )
        return

    found = found or set()
    checked = checked or set()
    heights = heights or {}
    bad_nodes = bad_nodes or set()

    positions, edges = get_positions(root)

    # Рисуем связи между вершинами
    for parent, child in edges:
        x1, y1 = positions[parent]
        x2, y2 = positions[child]

        ax.plot(
            [x1, x2], [y1, y2],
            color=MUTED, linewidth=1.5,
            zorder=1
        )

    # Рисуем вершины
    for value, (x, y) in positions.items():

        if value in bad_nodes:
            color = RED
        elif value == current:
            color = ORANGE
        elif value in found or value in checked:
            color = GREEN
        else:
            color = BLUE

        circle = Circle(
            (x, y), 0.22,
            facecolor=color,
            edgecolor="white",
            linewidth=1,
            zorder=2
        )

        ax.add_patch(circle)

        ax.text(
            x, y, str(value),
            color="white",
            fontsize=9,
            ha="center",
            va="center",
            fontweight="bold",
            zorder=3
        )

        if show_heights and value in heights:
            left_h, right_h = heights[value]

            ax.text(
                x, y - 0.32,
                f"{left_h} | {right_h}",
                color=TEXT,
                fontsize=7,
                ha="center",
                va="top"
            )

    max_depth = max(abs(y) for x, y in positions.values())
    max_x = max(x for x, y in positions.values())

    ax.set_xlim(-0.7, max_x + 0.7)
    ax.set_ylim(-max_depth - 0.8, 0.7)


# 1. ВЕРШИНЫ С ОДНИМ РЕБЁНКОМ

def build_branch_steps(root):
    steps = []
    result = []
    stack = [root] if root else []

    while stack:
        node = stack.pop()

        has_left = node.left is not None
        has_right = node.right is not None

        if has_left != has_right:
            result.append(node.value)
            message = f"Вершина {node.value} имеет только одного ребёнка"
        else:
            message = f"Вершина {node.value} не подходит"

        steps.append({
            "current": node.value,
            "found": set(result),
            "message": message
        })

        if node.right:
            stack.append(node.right)

        if node.left:
            stack.append(node.left)

    result.sort()

    steps.append({
        "current": None,
        "found": set(result),
        "message": (
            "Результат: " + ", ".join(map(str, result))
            if result else "Вершин с одним ребёнком нет"
        )
    })

    return steps, result


# 2. ПРОВЕРКА СБАЛАНСИРОВАННОСТИ

def build_balance_steps(root):
    steps = []
    heights = {}
    checked = set()
    bad_nodes = set()
    balanced = True

    def calculate(node):
        nonlocal balanced

        if node is None:
            return 0

        left_height = calculate(node.left)
        right_height = calculate(node.right)

        difference = abs(left_height - right_height)

        heights[node.value] = (left_height, right_height)
        checked.add(node.value)

        if difference > 1:
            balanced = False
            bad_nodes.add(node.value)
            message = (
                f"Вершина {node.value}: разница высот = {difference}. "
                "Нарушен баланс!"
            )
        else:
            message = (
                f"Вершина {node.value}: левая высота = {left_height}, "
                f"правая высота = {right_height}"
            )

        steps.append({
            "current": node.value,
            "heights": heights.copy(),
            "checked": checked.copy(),
            "bad_nodes": bad_nodes.copy(),
            "balanced": balanced,
            "message": message
        })

        return max(left_height, right_height) + 1

    calculate(root)

    steps.append({
        "current": None,
        "heights": heights.copy(),
        "checked": checked.copy(),
        "bad_nodes": bad_nodes.copy(),
        "balanced": balanced,
        "message": (
            "Дерево сбалансировано — YES"
            if balanced else "Дерево не сбалансировано — NO"
        )
    })

    return steps, balanced


# ПОДГОТОВКА КАДРОВ

def build_animation_steps(values):
    events = []

    # Построение дерева
    for i in range(len(values)):
        events.append({
            "stage": "build",
            "values": values[:i + 1],
            "current": values[i],
            "message": f"Добавляем вершину {values[i]}"
        })

    root = build_tree(values)

    # Поиск вершин с одним ребёнком
    branch_steps, branch_result = build_branch_steps(root)

    for step in branch_steps:
        events.append({
            "stage": "branches",
            "values": values,
            "branch": step,
            "branch_result": branch_result
        })

    # Проверка сбалансированности
    balance_steps, balanced = build_balance_steps(root)

    for step in balance_steps:
        events.append({
            "stage": "balance",
            "values": values,
            "branch_result": branch_result,
            "balance": step,
            "balanced": balanced
        })

    return events


# ВИЗУАЛИЗАЦИЯ

def main():
    numbers = list(map(int, input("Введите числа: ").split()))

    values = []
    seen = set()

    for value in numbers:
        if value == 0:
            break
        if value not in seen:
            values.append(value)
            seen.add(value)

    events = build_animation_steps(values)

    if not events:
        print("Дерево пустое.")
        return

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 9))

    fig.patch.set_facecolor(BACKGROUND)

    plt.subplots_adjust(
        left=0.05,
        right=0.95,
        top=0.90,
        bottom=0.19,
        hspace=0.48
    )

    paused = [False]
    animation = [None]

    def update(frame):
        event = events[frame]
        stage = event["stage"]

        if stage == "build":
            root = build_tree(event["values"])

            draw_tree(
                ax1, root,
                current=event["current"],
                title="ПОСТРОЕНИЕ ДЕРЕВА"
            )

            draw_tree(
                ax2, root,
                current=event["current"],
                title="ПОСТРОЕНИЕ ДЕРЕВА"
            )

            message = event["message"]

            ax1.text(
                0.5, -0.12, message,
                color=TEXT, fontsize=9,
                ha="center", transform=ax1.transAxes
            )

        elif stage == "branches":
            root = build_tree(event["values"])
            step = event["branch"]

            draw_tree(
                ax1, root,
                current=step["current"],
                found=step["found"],
                title="ПОИСК ВЕРШИН С ОДНИМ РЕБЁНКОМ"
            )

            draw_tree(
                ax2, root,
                title="РЕЗУЛЬТАТ ПОИСКА"
            )
            
            if step["current"] is None:
                ax1.text(
                    0.5, -0.12,
                    "Вершины с одним ребёнком: " +
                    (", ".join(map(str, event["branch_result"]))
                    if event["branch_result"] else "нет"),
                    color=GREEN, fontsize=9,
                    ha="center", transform=ax1.transAxes
                )


        elif stage == "balance":
            root = build_tree(event["values"])
            step = event["balance"]

            draw_tree(
                ax1, root,
                found=event["branch_result"],
                title="ВЕРШИНЫ С ОДНИМ РЕБЁНКОМ"
            )

            draw_tree(
                ax2, root,
                current=step["current"],
                checked=step["checked"],
                heights=step["heights"],
                bad_nodes=step["bad_nodes"],
                show_heights=True,
                title="ПРОВЕРКА СБАЛАНСИРОВАННОСТИ"
            )

            ax2.text(
                0.5, -0.12, step["message"],
                color=RED if step["bad_nodes"] else
                GREEN if step["current"] is None else TEXT,
                fontsize=9, ha="center",
                transform=ax2.transAxes
            )

            ax1.text(
                0.5, -0.12,
                "Вершины с одним ребёнком: " +
                (", ".join(map(str, event["branch_result"]))
                if event["branch_result"] else "нет"),
                color=GREEN, fontsize=9,
                ha="center", transform=ax1.transAxes
            )

        return []

    # Кнопка паузы
    ax_pause = plt.axes([0.38, 0.04, 0.12, 0.06])
    ax_restart = plt.axes([0.52, 0.04, 0.12, 0.06])

    pause_button = Button(
        ax_pause, "ПАУЗА",
        color=PANEL, hovercolor=BLUE
    )

    restart_button = Button(
        ax_restart, "ЗАНОВО",
        color=PANEL, hovercolor=BLUE
    )

    for button in (pause_button, restart_button):
        button.label.set_color(TEXT)
        button.label.set_fontsize(10)

    def toggle_pause(event):
        anim = animation[0]

        if anim is None or anim.event_source is None:
            return

        if paused[0]:
            anim.resume()
            pause_button.label.set_text("ПАУЗА")
            paused[0] = False
        else:
            anim.pause()
            pause_button.label.set_text("ПРОДОЛЖИТЬ")
            paused[0] = True

        fig.canvas.draw_idle()

    def restart(event):
        anim = animation[0]

        if anim is not None and anim.event_source is not None:
            anim.event_source.stop()

        paused[0] = False
        pause_button.label.set_text("ПАУЗА")

        update(0)

        if anim is None or anim.event_source is None:
            animation[0] = FuncAnimation(
                fig,
                update,
                frames=range(len(events)),
                interval=900,
                repeat=False,
                cache_frame_data=False
            )
        else:
            anim.frame_seq = anim.new_frame_seq()
            anim.event_source.start()

        fig.canvas.draw_idle()

    pause_button.on_clicked(toggle_pause)
    restart_button.on_clicked(restart)

    # Легенда
    fig.text(
        0.5, 0.13,
        "СИНИЙ — обычная вершина     "
        "ОРАНЖЕВЫЙ — текущая проверка     "
        "ЗЕЛЁНЫЙ — найденная/проверенная вершина",
        color=TEXT, fontsize=8, ha="center"
    )

    fig.text(
        0.5, 0.10,
        "КРАСНЫЙ — нарушение баланса",
        color=RED, fontsize=8, ha="center"
    )

    animation[0] = FuncAnimation(
        fig,
        update,
        frames=range(len(events)),
        interval=900,
        repeat=False,
        cache_frame_data=False
    )

    update(0)
    plt.show()


if __name__ == "__main__":
    main()