def floyd_warshall(n, graph):
    distances = [row[:] for row in graph]

    for k in range(n):
        for i in range(n):
            for j in range(n):
                new_distance = distances[i][k] + distances[k][j]

                if new_distance < distances[i][j]:
                    distances[i][j] = new_distance

    return distances


def main():
    print("Ввод:")

    n, m = map(int, input().split())

    INF = float("inf")

    graph = [[INF] * n for _ in range(n)]

    for i in range(n):
        graph[i][i] = 0

    for _ in range(m):
        u, v, w = map(int, input().split())

        u -= 1
        v -= 1

        graph[u][v] = min(graph[u][v], w)
        graph[v][u] = min(graph[v][u], w)

    distances = floyd_warshall(n, graph)

    best_vertex = 0
    best_max_distance = INF

    for i in range(n):
        max_distance = max(distances[i])

        if max_distance < best_max_distance:
            best_max_distance = max_distance
            best_vertex = i
    
    print("\nВывод:")
    print(best_vertex + 1)


if __name__ == "__main__":
    main()
