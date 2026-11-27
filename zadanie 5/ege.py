import heapq


def dijkstra(graph, start, n):
    distances = [float("inf")] * (n + 1)
    distances[start] = 0

    priority_queue = [(0, start)]

    while priority_queue:
        current_distance, vertex = heapq.heappop(priority_queue)

        if current_distance > distances[vertex]:
            continue

        for neighbor, weight in graph[vertex]:
            new_distance = current_distance + weight

            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                heapq.heappush(
                    priority_queue,
                    (new_distance, neighbor)
                )

    return distances


def main():
    print("Ввод:")

    n, m, k, capital = map(int, input().split())

    cities = list(map(int, input().split()))

    graph = [[] for _ in range(n + 1)]

    for _ in range(m):
        u, v, t = map(int, input().split())

        graph[u].append((v, t))
        graph[v].append((u, t))

    distances = dijkstra(graph, capital, n)

    result = []

    for city in cities:
        result.append((city, distances[city]))

    result.sort(key=lambda item: (item[1], item[0]))
    
    print("\nВывод:")
    for city, time in result:
        print(city, time)


if __name__ == "__main__":
    main()
