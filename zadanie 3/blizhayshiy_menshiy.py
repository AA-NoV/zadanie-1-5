
def nearest_smaller_right(arr):
    n = len(arr)
    result = [-1] * n
    stack = []

    for i in range(n):
        while stack and arr[i] < arr[stack[-1]]:
            index = stack.pop()
            result[index] = i

        stack.append(i)

    return result


def main():
    print("Ближайший меньший")

    n = int(input("Введите количество элементов N: "))
    arr = list(map(int, input("Введите элементы массива: ").split()))

    if len(arr) != n:
        print(f"Ошибка: ожидалось {n} элементов, получено {len(arr)}.")
        return

    result = nearest_smaller_right(arr)

    print(f"Индексы ближайших меньших: {' '.join(map(str, result))}")


if __name__ == "__main__":
    main()
