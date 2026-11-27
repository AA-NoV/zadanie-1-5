import heapq
import math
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


def circular_positions(n):
    """Располагает вершины по окружности."""
    positions = {}
    if n == 1:
        return {1: (0, 0)}

    for vertex in range(1, n + 1):
        angle = 2 * math.pi * (vertex - 1) / n - math.pi / 2
        positions[vertex] = (math.cos(angle), math.sin(angle))

    return positions


def draw_graph(ax, n, edges, current=None, visited=None,
               highlighted=None, final_nodes=None, title="",
               edge_labels=True, status=None):
    ax.clear()
    ax.set_facecolor(PANEL)
    ax.set_title(title, color=TEXT, fontsize=11, pad=12)
    ax.axis("off")

    if n == 0:
        ax.text(0.5, 0.5, "Граф не задан", color=MUTED,
                ha="center", va="center", transform=ax.transAxes)
        return

    visited = visited or set()
    highlighted = highlighted or set()
    final_nodes = final_nodes or set()
    positions = circular_positions(n)

    # Рёбра
    for u, v, weight in edges:
        x1, y1 = positions[u]
        x2, y2 = positions[v]
        ax.plot([x1, x2], [y1, y2], color=MUTED,
                linewidth=1.2, alpha=0.75, zorder=1)

        if edge_labels:
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2
            ax.text(mx, my, str(weight), color=TEXT, fontsize=7,
                    ha="center", va="center",
                    bbox=dict(facecolor=PANEL, edgecolor="none", pad=1),
                    zorder=2)

    # Вершины
    for vertex, (x, y) in positions.items():
        if vertex in final_nodes:
            color = GREEN
        elif vertex == current:
            color = ORANGE
        elif vertex in highlighted:
            color = PINK
        elif vertex in visited:
            color = GREEN
        else:
            color = BLUE

        circle = Circle((x, y), 0.075 if n > 25 else 0.09,
                        facecolor=color, edgecolor="white",
                        linewidth=0.8, zorder=3)
        ax.add_patch(circle)
        ax.text(x, y, str(vertex), color="white",
                fontsize=6 if n > 35 else 8,
                ha="center", va="center", fontweight="bold", zorder=4)

    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-1.25, 1.25)

    if status:
        ax.text(0.5, -0.08, status, color=TEXT, fontsize=8,
                ha="center", va="top", transform=ax.transAxes)


# -------------------------------------------------------------------
# 1. ЕГЭ — ДЕЙКСТРА
# -------------------------------------------------------------------

def build_ege_events(n, edges, cities, capital):
    graph = [[] for _ in range(n + 1)]
    for u, v, weight in edges:
        graph[u].append((v, weight))
        graph[v].append((u, weight))

    distances = [float("inf")] * (n + 1)
    distances[capital] = 0

    events = [{
        "current": None,
        "visited": set(),
        "highlighted": set(),
        "message": f"Начинаем поиск кратчайших путей из столицы {capital}",
        "distances": distances[:]
    }]

    queue = [(0, capital)]
    visited = set()

    while queue:
        current_distance, vertex = heapq.heappop(queue)

        if current_distance != distances[vertex] or vertex in visited:
            continue

        visited.add(vertex)
        events.append({
            "current": vertex,
            "visited": visited.copy(),
            "highlighted": set(),
            "message": f"Выбрана вершина {vertex}. Текущее расстояние: {current_distance}",
            "distances": distances[:]
        })

        for neighbor, weight in graph[vertex]:
            new_distance = current_distance + weight

            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                heapq.heappush(queue, (new_distance, neighbor))

                events.append({
                    "current": vertex,
                    "visited": visited.copy(),
                    "highlighted": {neighbor},
                    "message": (
                        f"Обновляем путь до {neighbor}: "
                        f"{new_distance}"
                    ),
                    "distances": distances[:]
                })

    result = sorted(
        [(city, distances[city]) for city in cities],
        key=lambda item: (item[1], item[0])
    )

    arrived = set()
    for city, time in result:
        arrived.add(city)
        events.append({
            "current": None,
            "visited": visited.copy(),
            "highlighted": set(),
            "final_nodes": arrived.copy(),
            "message": f"Город {city}: грузовик прибыл через {time}",
            "distances": distances[:]
        })

    events.append({
        "current": None,
        "visited": visited.copy(),
        "highlighted": set(),
        "final_nodes": set(cities),
        "message": "Все грузовики прибыли. Порядок указан по времени прибытия.",
        "distances": distances[:]
    })

    return events, result


# -------------------------------------------------------------------
# 2. РАЗВИВАЕМ ИНФРАСТРУКТУРУ — ФЛОЙД — УОРШЕЛЛ
# -------------------------------------------------------------------

def build_infrastructure_events(n, edges):
    inf = float("inf")
    distances = [[inf] * n for _ in range(n)]

    for i in range(n):
        distances[i][i] = 0

    for u, v, weight in edges:
        u -= 1
        v -= 1
        distances[u][v] = min(distances[u][v], weight)
        distances[v][u] = min(distances[v][u], weight)

    events = [{
        "current": None,
        "message": "Начинаем поиск кратчайших расстояний между всеми площадками",
        "improved": 0
    }]

    for k in range(n):
        improved = 0

        for i in range(n):
            for j in range(n):
                if distances[i][k] == inf or distances[k][j] == inf:
                    continue

                new_distance = distances[i][k] + distances[k][j]

                if new_distance < distances[i][j]:
                    distances[i][j] = new_distance
                    improved += 1

        events.append({
            "current": k + 1,
            "message": (
                f"Проверяем пути через площадку {k + 1}. "
                f"Улучшено расстояний: {improved}"
            ),
            "improved": improved
        })

    best_vertex = 1
    best_max_distance = inf
    eccentricities = []

    for i in range(n):
        max_distance = max(distances[i])
        eccentricities.append(max_distance)

        if max_distance < best_max_distance:
            best_max_distance = max_distance
            best_vertex = i + 1

    events.append({
        "current": None,
        "best_vertex": best_vertex,
        "message": (
            f"Оптимальная площадка: {best_vertex}. "
            f"Максимальное расстояние: {best_max_distance}"
        ),
        "improved": 0
    })

    return events, best_vertex, eccentricities


def read_input():
    print("ЗАДАНИЕ 1. ЕГЭ")
    print("Введите N, M, K и номер столицы:")
    n1, m1, k, capital = map(int, input().split())

    print("Введите номера городов:")
    cities = list(map(int, input().split()))

    edges1 = []
    print("Введите дороги: начало, конец, время:")
    for _ in range(m1):
        u, v, weight = map(int, input().split())
        edges1.append((u, v, weight))

    print("\nЗАДАНИЕ 2. РАЗВИВАЕМ ИНФРАСТРУКТУРУ")
    print("Введите количество площадок N и дорог M:")
    n2, m2 = map(int, input().split())

    edges2 = []
    print("Введите дороги: начало, конец, длина:")
    for _ in range(m2):
        u, v, weight = map(int, input().split())
        edges2.append((u, v, weight))

    return n1, edges1, cities, capital, n2, edges2


def main():
    n1, edges1, cities, capital, n2, edges2 = read_input()

    ege_events, ege_result = build_ege_events(
        n1, edges1, cities, capital
    )
    infra_events, best_vertex, eccentricities = (
        build_infrastructure_events(n2, edges2)
    )

    print("\nРЕЗУЛЬТАТ. ЕГЭ")
    for city, time in ege_result:
        print(city, time)

    print("\nРЕЗУЛЬТАТ. ИНФРАСТРУКТУРА")
    print(best_vertex)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 9))
    fig.patch.set_facecolor(BACKGROUND)

    plt.subplots_adjust(
        left=0.05, right=0.95, top=0.94,
        bottom=0.19, hspace=0.48
    )

    paused = [False]
    animation = [None]
    total_frames = max(len(ege_events), len(infra_events))

    def update(frame):
        ege_step = ege_events[min(frame, len(ege_events) - 1)]
        infra_step = infra_events[min(frame, len(infra_events) - 1)]

        draw_graph(
            ax1, n1, edges1,
            current=ege_step.get("current"),
            visited=ege_step.get("visited"),
            highlighted=ege_step.get("highlighted"),
            final_nodes=ege_step.get("final_nodes"),
            title="1. ЕГЭ",
            status=ege_step["message"]
        )

        infra_current = infra_step.get("current")
        final_nodes = set()
        if infra_step.get("best_vertex") is not None:
            final_nodes.add(infra_step["best_vertex"])

        draw_graph(
            ax2, n2, edges2,
            current=infra_current,
            final_nodes=final_nodes,
            title="2. РАЗВИВАЕМ ИНФРАСТРУКТУРУ",
            status=infra_step["message"]
        )

        return []

    # Кнопки управления
    ax_pause = plt.axes([0.37, 0.045, 0.12, 0.06])
    ax_restart = plt.axes([0.51, 0.045, 0.12, 0.06])

    pause_button = Button(ax_pause, "ПАУЗА",
                          color=PANEL, hovercolor=BLUE)
    restart_button = Button(ax_restart, "ЗАНОВО",
                            color=PANEL, hovercolor=BLUE)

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

        animation[0] = FuncAnimation(
            fig, update,
            frames=range(total_frames),
            interval=800,
            repeat=False,
            cache_frame_data=False
        )
        fig.canvas.draw_idle()

    pause_button.on_clicked(toggle_pause)
    restart_button.on_clicked(restart)

    # Легенда
    fig.text(
        0.5, 0.13,
        "СИНИЙ — обычная вершина     "
        "ОРАНЖЕВЫЙ — текущая вершина     "
        "РОЗОВЫЙ — обновляемая вершина     "
        "ЗЕЛЁНЫЙ — посещённая/итоговая",
        color=TEXT, fontsize=8, ha="center"
    )

    animation[0] = FuncAnimation(
        fig, update,
        frames=range(total_frames),
        interval=800,
        repeat=False,
        cache_frame_data=False
    )

    update(0)
    plt.show()


if __name__ == "__main__":
    main()
