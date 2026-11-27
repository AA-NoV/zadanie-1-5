
def prefix_function(s):
    pi = [0] * len(s)

    for i in range(1, len(s)):
        j = pi[i - 1]

        while j > 0 and s[i] != s[j]:
            j = pi[j - 1]

        if s[i] == s[j]:
            j += 1

        pi[i] = j

    return pi


def find_occurrences(s, t):
    pi = prefix_function(t)
    result = []
    j = 0

    for i in range(len(s)):
        while j > 0 and s[i] != t[j]:
            j = pi[j - 1]

        if s[i] == t[j]:
            j += 1

        if j == len(t):
            result.append(i - len(t) + 1)
            j = pi[j - 1]

    return result


def main():
    s = input("Введите строку s: ").strip()
    t = input("Введите строку t: ").strip()

    result = find_occurrences(s, t)
    if result:
        print(f"Индексы вхождений: {' '.join(map(str, result))}")
    else:
        print("Совпадений не найдено")

if __name__ == "__main__":
    main()
