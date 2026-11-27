
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button


# Алгоритм КМП

def prefix_function(t):
    pi = [0] * len(t)

    for i in range(1, len(t)):
        j = pi[i - 1]

        while j > 0 and t[i] != t[j]:
            j = pi[j - 1]

        if t[i] == t[j]:
            j += 1

        pi[i] = j

    return pi


def kmp_steps(s, t):
    pi = prefix_function(t)
    steps = []
    matches = []
    j = 0

    for i in range(len(s)):
        while j > 0 and s[i] != t[j]:
            steps.append({
                "i": i,
                "j": j,
                "matched": False,
                "fallback": True,
                "matches": matches.copy()
            })

            j = pi[j - 1]

        steps.append({
            "i": i,
            "j": j,
            "matched": s[i] == t[j],
            "fallback": False,
            "matches": matches.copy()
        })

        if s[i] == t[j]:
            j += 1

        if j == len(t):
            matches.append(i - len(t) + 1)

            steps.append({
                "i": i,
                "j": j - 1,
                "matched": True,
                "fallback": False,
                "matches": matches.copy(),
                "found": True
            })

            j = pi[j - 1]

    return steps, matches, pi


# Циклический сдвиг

def rotation_steps(s, t):
    if len(s) != len(t):
        return [], -1

    current = s
    rotations = [current]

    for shift in range(1, len(s) + 1):
        current = current[-1] + current[:-1]
        rotations.append(current)

        if current == t:
            return rotations, shift

    return rotations, -1


# Визуализация

def visualize(s, t):
    kmp, matches, pi = kmp_steps(s, t)
    rotations, shift = rotation_steps(s, t)

    fig = plt.figure(figsize=(14, 8), facecolor="#0b1020")

    ax1 = fig.add_axes([0.07, 0.52, 0.86, 0.36])
    ax2 = fig.add_axes([0.07, 0.20, 0.86, 0.22])

    for ax in [ax1, ax2]:
        ax.set_facecolor("#151e33")
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color("#34445f")

    fig.text(
        0.5, 0.96,
        "ПОИСК ПОДСТРОКИ И ЦИКЛИЧЕСКИЙ СДВИГ",
        ha="center",
        va="center",
        color="#e8edf7",
        fontsize=17,
        fontweight="bold"
    )

    # ---------- Верхняя панель ----------

    ax1.set_title(
        "ПОИСК ПОДСТРОКИ — КМП",
        color="#e8edf7",
        fontsize=13,
        pad=15
    )

    bars_s = []
    bars_t = []

    for i, char in enumerate(s):
        bars_s.append(
            ax1.text(
                i, 1.5, char,
                ha="center", va="center",
                fontsize=14,
                color="#e8edf7",
                bbox=dict(
                    boxstyle="round,pad=0.5",
                    facecolor="#263957",
                    edgecolor="#477bdb"
                )
            )
        )

    for i, char in enumerate(t):
        bars_t.append(
            ax1.text(
                i, 0.5, char,
                ha="center", va="center",
                fontsize=14,
                color="#e8edf7",
                bbox=dict(
                    boxstyle="round,pad=0.5",
                    facecolor="#263957",
                    edgecolor="#477bdb"
                )
            )
        )

    ax1.set_xlim(-1, max(len(s), len(t)) + 1)
    ax1.set_ylim(0, 2.5)

    label_s = ax1.text(
        -0.8, 1.5, "S:",
        color="#aab8d2",
        fontsize=12,
        ha="right"
    )

    label_t = ax1.text(
        -0.8, 0.5, "T:",
        color="#aab8d2",
        fontsize=12,
        ha="right"
    )

    info = ax1.text(
        0.5, -0.12,
        "",
        transform=ax1.transAxes,
        ha="center",
        color="#e8edf7",
        fontsize=10
    )

    # ---------- Нижняя панель ----------

    ax2.set_title(
        "ЦИКЛИЧЕСКИЙ СДВИГ ВПРАВО",
        color="#e8edf7",
        fontsize=13,
        pad=12
    )

    rotation_text = ax2.text(
        0.5, 0.65, "",
        transform=ax2.transAxes,
        ha="center",
        va="center",
        fontsize=18,
        color="#e8edf7"
    )

    target_text = ax2.text(
        0.5, 0.25, "",
        transform=ax2.transAxes,
        ha="center",
        va="center",
        fontsize=18,
        color="#42d6a4"
    )

    shift_info = ax2.text(
        0.5, -0.15, "",
        transform=ax2.transAxes,
        ha="center",
        color="#aab8d2",
        fontsize=10
    )

    # ---------- Анимация ----------

    total_frames = max(len(kmp), len(rotations), 1)

    def update(frame):
        # Поиск подстроки
        if frame < len(kmp):
            step = kmp[frame]

            for bar in bars_s:
                bar.set_color("#e8edf7")
                bar.set_bbox(dict(
                    boxstyle="round,pad=0.5",
                    facecolor="#263957",
                    edgecolor="#477bdb"
                ))

            for bar in bars_t:
                bar.set_color("#e8edf7")
                bar.set_bbox(dict(
                    boxstyle="round,pad=0.5",
                    facecolor="#263957",
                    edgecolor="#477bdb"
                ))

            # Найденные вхождения
            for pos in step["matches"]:
                for idx in range(pos, pos + len(t)):
                    bars_s[idx].set_bbox(dict(
                        boxstyle="round,pad=0.5",
                        facecolor="#1b654f",
                        edgecolor="#42d6a4"
                    ))

            i = step["i"]
            j = step["j"]

            if j < len(t):
                pos = i - j

                for idx in range(j):
                    bars_t[idx].set_bbox(dict(
                        boxstyle="round,pad=0.5",
                        facecolor="#1b654f",
                        edgecolor="#42d6a4"
                    ))

                if 0 <= pos + j < len(s):
                    bars_s[pos + j].set_bbox(dict(
                        boxstyle="round,pad=0.5",
                        facecolor="#ffb347",
                        edgecolor="#ffb347"
                    ))

                    bars_t[j].set_bbox(dict(
                        boxstyle="round,pad=0.5",
                        facecolor="#ffb347",
                        edgecolor="#ffb347"
                    ))

                if step.get("fallback"):
                    info.set_text(
                        f"Несовпадение. Используем префикс-функцию. "
                        f"i = {i}, j = {j}"
                    )
                else:
                    info.set_text(
                        f"Сравниваем символы. i = {i}, j = {j}"
                    )

            if step.get("found"):
                info.set_text(
                f"Найдены вхождения: "
                f"{', '.join(map(str, step['matches']))}"
                )
            if frame == len(kmp) - 1:
                if not matches:
                    info.set_text("Совпадений не найдено")
                    info.set_color("#ff4f91")
                else:
                    info.set_text(
                        f"Найдены вхождения: {', '.join(map(str, matches))}"
                    )
                    info.set_color("#42d6a4")

        # Циклический сдвиг
        if shift == -1:
            rotation_text.set_text("  ".join(s))
            target_text.set_text("  ".join(t))
            shift_info.set_text("Циклический сдвиг невозможен")
            shift_info.set_color("#ff4f91")

        elif frame < len(rotations):
            current = rotations[frame]

            rotation_text.set_text("  ".join(current))
            target_text.set_text("  ".join(t))

            if current == t:
                shift_info.set_text(
                    f"Совпадение! Минимальный сдвиг вправо: {shift}"
                )
                shift_info.set_color("#42d6a4")
            else:
                shift_info.set_text(f"Сдвиг вправо: {frame}")
                shift_info.set_color("#aab8d2")

        else:
            rotation_text.set_text("  ".join(rotations[-1]))

        return bars_s + bars_t + [
            info, rotation_text, target_text, shift_info
        ]

    animation = FuncAnimation(
        fig,
        update,
        frames=total_frames,
        interval=700,
        repeat=False,
        blit=False,
        cache_frame_data=False
    )

    paused = [False]

    button_ax = fig.add_axes([0.40, 0.07, 0.20, 0.06])

    pause_button = Button(
        button_ax,
        "ПАУЗА",
        color="#151e33",
        hovercolor="#263957"
    )

    pause_button.label.set_color("#e8edf7")

    def toggle_pause(event):
        if paused[0]:
            animation.resume()
            pause_button.label.set_text("ПАУЗА")
            paused[0] = False
        else:
            animation.pause()
            pause_button.label.set_text("ПРОДОЛЖИТЬ")
            paused[0] = True

    pause_button.on_clicked(toggle_pause)

    plt.show()


# ---------- Запуск ----------

if __name__ == "__main__":
    s = input("Введите строку S: ")
    t = input("Введите строку T: ")

    visualize(s, t)
