
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button
from matplotlib.patches import Rectangle

BACKGROUND = "#0b1020"
PANEL = "#151e33"
TEXT = "#e8edf7"
BLUE = "#477bdb"
ORANGE = "#ff9f43"
PINK = "#ed72b7"
GREEN = "#42d6a4"
RED = "#ff5c70"
MUTED = "#8998b5"

# Получение ПСП

def build_psp_steps(s):
    balance = 0
    deletions = 0
    open_indices = []
    removed = set()
    steps = []

    for i, char in enumerate(s):

        if char == "(":
            balance += 1
            open_indices.append(i)
            message = f"Символ '(' — увеличиваем баланс до {balance}"

        else:
            if balance > 0:
                balance -= 1
                open_indices.pop()
                message = f"Символ ')' — закрываем скобку, баланс: {balance}"
            else:
                deletions += 1
                removed.add(i)
                message = "Лишняя закрывающая скобка — удаляем её"

        steps.append({
            "current": i,
            "balance": balance,
            "deletions": deletions,
            "removed": removed.copy(),
            "message": message
        })

    for i in open_indices:
        removed.add(i)

    deletions += len(open_indices)

    steps.append({
        "current": None,
        "balance": 0,
        "deletions": deletions,
        "removed": removed.copy(),
        "message": f"Готово! Минимальное количество удалений: {deletions}"
    })

    return steps


def draw_psp(ax, s, step):
    ax.clear()
    ax.set_facecolor(PANEL)
    ax.axis("off")

    ax.set_title(
        "ПОЛУЧЕНИЕ ПРАВИЛЬНОЙ СКОБОЧНОЙ ПОСЛЕДОВАТЕЛЬНОСТИ",
        color=TEXT,
        fontsize=12,
        pad=15
    )

    if not s:
        ax.text(0.5, 0.55, "Пустая последовательность",
                color=TEXT, ha="center", fontsize=12,
                transform=ax.transAxes)
        return

    width = min(0.75, 9.0 / len(s))
    gap = width * 0.18
    total_width = len(s) * (width + gap) - gap
    start_x = (10 - total_width) / 2

    for i, char in enumerate(s):
        x = start_x + i * (width + gap)

        if i in step["removed"]:
            color = RED
        elif i == step["current"]:
            color = PINK
        elif step["current"] is None or i < step["current"]:
            color = GREEN
        else:
            color = BLUE

        rect = Rectangle(
            (x, 0.48), width, 0.28,
            facecolor=color,
            edgecolor="white",
            linewidth=0.8
        )
        ax.add_patch(rect)

        ax.text(
            x + width / 2, 0.62, char,
            color="white", fontsize=14,
            ha="center", va="center",
            fontweight="bold"
        )

        ax.text(
            x + width / 2, 0.39, str(i),
            color=MUTED, fontsize=8,
            ha="center"
        )

    ax.text(
        0.5, 0.25,
        f"Баланс: {step['balance']}     Удалений: {step['deletions']}",
        color=TEXT, fontsize=11,
        ha="center", transform=ax.transAxes
    )

    ax.text(
        0.5, 0.08, step["message"],
        color=GREEN if step["current"] is None else TEXT,
        fontsize=10, ha="center",
        transform=ax.transAxes
    )

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1)


# Ближайший меньший

def build_nearest_steps(arr):
    n = len(arr)
    result = [-1] * n
    stack = []
    steps = []

    steps.append({
        "current": None,
        "stack": stack.copy(),
        "result": result.copy(),
        "message": "Начинаем обход массива слева направо"
    })

    for i in range(n):

        while stack:
            top = stack[-1]

            steps.append({
                "current": i,
                "stack": stack.copy(),
                "result": result.copy(),
                "message": (
                    f"Сравниваем {arr[i]} и {arr[top]} "
                    f"(индексы {i} и {top})"
                )
            })

            if arr[i] < arr[top]:
                index = stack.pop()
                result[index] = i

                steps.append({
                    "current": i,
                    "stack": stack.copy(),
                    "result": result.copy(),
                    "message": (
                        f"{arr[i]} меньше {arr[index]} — "
                        f"ответ для индекса {index}: {i}"
                    )
                })
            else:
                break

        stack.append(i)

        steps.append({
            "current": i,
            "stack": stack.copy(),
            "result": result.copy(),
            "message": f"Добавляем индекс {i} в стек"
        })

    steps.append({
        "current": None,
        "stack": stack.copy(),
        "result": result.copy(),
        "message": "Готово! Для оставшихся элементов меньший справа не найден"
    })

    return steps


def draw_nearest(ax, arr, step):
    ax.clear()
    ax.set_facecolor(PANEL)
    ax.axis("off")

    ax.set_title(
        "БЛИЖАЙШИЙ МЕНЬШИЙ ЭЛЕМЕНТ СПРАВА",
        color=TEXT,
        fontsize=12,
        pad=15
    )

    if not arr:
        ax.text(0.5, 0.55, "Пустой массив",
                color=TEXT, ha="center", fontsize=12,
                transform=ax.transAxes)
        return

    n = len(arr)
    width = min(0.75, 9.0 / n)
    gap = width * 0.18
    total_width = n * (width + gap) - gap
    start_x = (10 - total_width) / 2

    # Массив
    for i, value in enumerate(arr):
        x = start_x + i * (width + gap)

        if i == step["current"]:
            color = ORANGE
        elif step["result"][i] != -1:
            color = GREEN
        elif i in step["stack"]:
            color = PINK
        else:
            color = BLUE

        rect = Rectangle(
            (x, 0.66), width, 0.19,
            facecolor=color,
            edgecolor="white",
            linewidth=0.8
        )
        ax.add_patch(rect)

        ax.text(
            x + width / 2, 0.755, str(value),
            color="white", fontsize=10,
            ha="center", va="center",
            fontweight="bold"
        )

        ax.text(
            x + width / 2, 0.59, str(i),
            color=MUTED, fontsize=8,
            ha="center"
        )

    # Результат
    for i, value in enumerate(step["result"]):
        x = start_x + i * (width + gap)

        ax.text(
            x + width / 2, 0.36, str(value),
            color=GREEN if value != -1 else MUTED,
            fontsize=9, ha="center"
        )

    ax.text(
        0.5, 0.48, "Индексы ближайших меньших:",
        color=TEXT, fontsize=9,
        ha="center", transform=ax.transAxes
    )

    # Стек
    stack_text = " → ".join(
        f"{i} ({arr[i]})" for i in step["stack"]
    )

    if not stack_text:
        stack_text = "пуст"

    ax.text(
        0.5, 0.25, f"Стек индексов: {stack_text}",
        color=PINK, fontsize=10,
        ha="center", transform=ax.transAxes
    )

    ax.text(
        0.5, 0.08, step["message"],
        color=TEXT, fontsize=9,
        ha="center", transform=ax.transAxes
    )

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1)

# Запуск визуализации

def main():
    s = input("Введите скобочную последовательность: ")

    n = int(input("Введите количество элементов массива N: "))
    arr = list(map(int, input("Введите элементы массива: ").split()))

    if len(arr) != n:
        print(f"Ошибка: ожидалось {n} элементов, получено {len(arr)}.")
        return

    if any(char not in "()" for char in s):
        print("Ошибка: строка должна содержать только круглые скобки.")
        return

    psp_steps = build_psp_steps(s)
    nearest_steps = build_nearest_steps(arr)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8))

    fig.patch.set_facecolor(BACKGROUND)

    plt.subplots_adjust(
        left=0.05,
        right=0.95,
        top=0.88,
        bottom=0.18,
        hspace=0.45
    )

    paused = [False]
    animation = [None]
    frame_index = [0]

    max_frames = max(len(psp_steps), len(nearest_steps))

    def update(frame):
        frame_index[0] = frame

        psp_index = min(frame, len(psp_steps) - 1)
        nearest_index = min(frame, len(nearest_steps) - 1)

        draw_psp(ax1, s, psp_steps[psp_index])
        draw_nearest(ax2, arr, nearest_steps[nearest_index])

        return []

    def toggle_pause(event):
        if paused[0]:
            animation[0].resume()
            pause_button.label.set_text("ПАУЗА")
            paused[0] = False
        else:
            animation[0].pause()
            pause_button.label.set_text("ПРОДОЛЖИТЬ")
            paused[0] = True

        fig.canvas.draw_idle()

    def restart(event):
        animation[0].event_source.stop()
        animation[0].frame_seq = animation[0].new_frame_seq()

        paused[0] = False
        pause_button.label.set_text("ПАУЗА")

        update(0)
        fig.canvas.draw_idle()

        animation[0].event_source.start()

    # Кнопки
    ax_pause = plt.axes([0.39, 0.045, 0.12, 0.065])
    ax_restart = plt.axes([0.53, 0.045, 0.12, 0.065])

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

    pause_button.on_clicked(toggle_pause)
    restart_button.on_clicked(restart)

    # Легенда
    fig.text(
        0.5, 0.125,
        "СИНИЙ — обычные элементы     "
        "ОРАНЖЕВЫЙ — текущая проверка     "
        "РОЗОВЫЙ — элемент в стеке     "
        "ЗЕЛЁНЫЙ — найденный результат",
        color=TEXT, fontsize=8, ha="center"
    )

    fig.text(
        0.5, 0.55,
        "КРАСНЫЙ — удаляемая скобка",
        color=RED, fontsize=8, ha="center"
    )

    animation[0] = FuncAnimation(
        fig,
        update,
        frames=range(max_frames),
        interval=700,
        repeat=True,
        cache_frame_data=False
    )

    update(0)
    plt.show()


if __name__ == "__main__":
    main()
