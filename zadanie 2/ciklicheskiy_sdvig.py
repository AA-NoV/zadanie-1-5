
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


def minimum_right_shift(s, t):
    if len(s) != len(t):
        return -1

    doubled = s + s[:-1]
    positions = find_occurrences(doubled, t)

    if not positions:
        return -1

    shifts = [(len(s) - pos) % len(s) for pos in positions]

    return min(shifts)


def main():
    s = input("Введите строку s: ").strip()
    t = input("Введите строку t: ").strip()

    result = minimum_right_shift(s, t)

    if result != -1:
        print(f"Минимальный сдвиг вправо: {result}")
    else:
        print("Циклический сдвиг невозможен")
        print("Результат: -1")

if __name__ == "__main__":
    main()