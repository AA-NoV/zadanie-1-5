
import random
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button

BACKGROUND = "#0b1020"
PANEL = "#151e33"
TEXT = "#e8edf7"
BLUE = "#477bdb"
ORANGE = "#ffb347"
PINK = "#ff4f91"
GREEN = "#42d6a4"

def save_state(states, arr, active=(), pivot=None,
               comparisons=0, swaps=0):
    states.append({
        "arr": arr.copy(),
        "active": active,
        "pivot": pivot,
        "comparisons": comparisons,
        "swaps": swaps
    })


# BUBBLE SORT

def bubble_sort(arr):
    arr = arr.copy()
    states = []

    comparisons = 0
    swaps = 0

    save_state(states, arr)

    n = len(arr)

    for i in range(n):
        changed = False

        for j in range(n - i - 1):
            comparisons += 1

            save_state(
                states, arr, (j, j + 1),
                comparisons=comparisons,
                swaps=swaps
            )

            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                changed = True

                save_state(
                    states, arr, (j, j + 1),
                    comparisons=comparisons,
                    swaps=swaps
                )

        if not changed:
            break

    save_state(
        states, arr,
        comparisons=comparisons,
        swaps=swaps
    )

    return states


# MERGE SORT

def merge_sort(arr):
    arr = arr.copy()
    states = []

    comparisons = 0
    swaps = 0

    save_state(states, arr)

    def sort(left, right):
        nonlocal comparisons, swaps

        if left >= right:
            return

        middle = (left + right) // 2

        sort(left, middle)
        sort(middle + 1, right)

        temp = []
        i = left
        j = middle + 1

        while i <= middle and j <= right:
            comparisons += 1

            if arr[i] <= arr[j]:
                temp.append(arr[i])
                i += 1
            else:
                temp.append(arr[j])
                j += 1

        temp.extend(arr[i:middle + 1])
        temp.extend(arr[j:right + 1])

        for k, value in enumerate(temp):
            arr[left + k] = value
            swaps += 1

            save_state(
                states, arr, (left + k,),
                comparisons=comparisons,
                swaps=swaps
            )

    if arr:
        sort(0, len(arr) - 1)

    save_state(
        states, arr,
        comparisons=comparisons,
        swaps=swaps
    )

    return states


# QUICK SORT

def quick_sort(arr):
    arr = arr.copy()
    states = []

    comparisons = 0
    swaps = 0

    save_state(states, arr)

    def sort(low, high):
        nonlocal comparisons, swaps

        if low >= high:
            return

        pivot = arr[high]
        i = low - 1

        for j in range(low, high):
            comparisons += 1

            save_state(
                states, arr, (j, high),
                pivot=high,
                comparisons=comparisons,
                swaps=swaps
            )

            if arr[j] <= pivot:
                i += 1

                if i != j:
                    arr[i], arr[j] = arr[j], arr[i]
                    swaps += 1

                save_state(
                    states, arr, (i, j),
                    pivot=high,
                    comparisons=comparisons,
                    swaps=swaps
                )

        if i + 1 != high:
            arr[i + 1], arr[high] = arr[high], arr[i + 1]
            swaps += 1

        save_state(
            states, arr, (i + 1, high),
            pivot=i + 1,
            comparisons=comparisons,
            swaps=swaps
        )

        sort(low, i)
        sort(i + 2, high)

    if arr:
        sort(0, len(arr) - 1)

    save_state(
        states, arr,
        comparisons=comparisons,
        swaps=swaps
    )

    return states


def visualize_sorting():

    random.seed()

    numbers = random.sample(range(5, 100), 25)

    algorithms = [
        ("BUBBLE SORT", bubble_sort(numbers)),
        ("MERGE SORT", merge_sort(numbers)),
        ("QUICK SORT", quick_sort(numbers))
    ]

    max_frames = max(len(states) for _, states in algorithms)

    plt.rcParams["font.family"] = "DejaVu Sans"

    fig = plt.figure(figsize=(16, 9), facecolor=BACKGROUND)

    fig.suptitle(
        "Визуализация сортировок",
        fontsize=25,
        fontweight="bold",
        color=TEXT,
        y=0.96
    )

    fig.text(
        0.5, 0.90,
        "Сравнение алгоритмов  /  Пошаговая анимация",
        ha="center",
        color="#8292b5",
        fontsize=10
    )

    axes = []
    bars_collection = []
    stats_collection = []

    max_value = max(numbers) + 15

    for i, (name, states) in enumerate(algorithms):

        ax = fig.add_axes([
            0.045 + i * 0.32,
            0.28,
            0.29,
            0.53
        ])

        ax.set_facecolor(PANEL)

        ax.set_title(
            name,
            color=TEXT,
            fontsize=14,
            fontweight="bold",
            pad=18
        )

        ax.set_ylim(0, max_value)
        ax.set_xlim(-0.5, len(numbers) - 0.5)

        ax.set_xticks([])
        ax.tick_params(axis="y", colors="#8292b5")

        ax.grid(
            axis="y",
            color="#34415c",
            alpha=0.4,
            linestyle="--"
        )

        for spine in ax.spines.values():
            spine.set_color("#283650")

        initial = states[0]["arr"]

        bars = ax.bar(
            range(len(numbers)),
            initial,
            color=BLUE,
            width=0.78,
            edgecolor="none"
        )

        stats = ax.text(
            0.5, -0.15,
            "Сравнения: 0    Обмены: 0",
            transform=ax.transAxes,
            ha="center",
            color="#aab8d2",
            fontsize=10
        )

        axes.append(ax)
        bars_collection.append(bars)
        stats_collection.append(stats)

    # Информация под графиками
    fig.text(
        0.5, 0.25,
        "Синий - обычные элементы     Оранжевый - сравниваемые элементы     Розовый - опорный элемент     Зелёный — отсортированные элементы",
        ha="center",
        color="#aab8d2",
        fontsize=9
    )

    # Кнопка паузы
    button_ax = fig.add_axes([0.40, 0.05, 0.20, 0.055])

    pause_button = Button(
        button_ax,
        "Пауза / Продолжить",
        color=PANEL,
        hovercolor="#263957"
    )

    pause_button.label.set_color(TEXT)

    def update(frame):

        for ax, bars, stats, (name, states) in zip(
            axes, bars_collection,
            stats_collection, algorithms
        ):

            index = min(frame, len(states) - 1)
            state = states[index]

            values = state["arr"]
            active = state["active"]
            pivot = state["pivot"]

            finished = index == len(states) - 1

            for i, bar in enumerate(bars):

                bar.set_height(values[i])

                if finished:
                    bar.set_color(GREEN)

                elif pivot is not None and i == pivot:
                    bar.set_color(PINK)

                elif i in active:
                    bar.set_color(ORANGE)

                else:
                    bar.set_color(BLUE)

            stats.set_text(
                f"Сравнения: {state['comparisons']}    "
                f"Обмены: {state['swaps']}"
            )

            if finished:
                ax.set_title(
                    name + "  ✓ Завершено",
                    color=GREEN,
                    fontsize=14,
                    fontweight="bold"
                )
            else:
                ax.set_title(
                    name,
                    color=TEXT,
                    fontsize=14,
                    fontweight="bold"
                )

        return []

    animation = FuncAnimation(
        fig,
        update,
        frames=max_frames,
        interval=110,
        repeat=False,
        blit=False,
        cache_frame_data=False
    )

    # Управление паузой

    paused = [False]

    def toggle_pause(event):
        paused[0] = not paused[0]

        if paused[0]:
            animation.pause()
            pause_button.label.set_text("RESUME")
        else:
            animation.resume()
            pause_button.label.set_text("PAUSE")

    pause_button.on_clicked(toggle_pause)

    plt.show()


if __name__ == "__main__":
    visualize_sorting()
