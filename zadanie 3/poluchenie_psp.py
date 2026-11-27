
def min_deletions(s):
    balance = 0
    deletions = 0

    for char in s:
        if char == '(':
            balance += 1

        elif char == ')':
            if balance > 0:
                balance -= 1
            else:
                deletions += 1

    deletions += balance

    return deletions


def main():
    print("Получение ПСП")
    s = input("Введите скобочную последовательность: ")

    result = min_deletions(s)

    print(f"Минимальное количество удалений: {result}")


if __name__ == "__main__":
    main()
