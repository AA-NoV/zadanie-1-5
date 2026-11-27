
class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def insert(root, value):
    if root is None:
        return Node(value)

    current = root

    while True:
        if value < current.value:
            if current.left is None:
                current.left = Node(value)
                break
            current = current.left

        elif value > current.value:
            if current.right is None:
                current.right = Node(value)
                break
            current = current.right

        else:
            break

    return root


def check_balance(node):
    if node is None:
        return 0

    left_height = check_balance(node.left)

    if left_height == -1:
        return -1

    right_height = check_balance(node.right)

    if right_height == -1:
        return -1

    if abs(left_height - right_height) > 1:
        return -1

    return max(left_height, right_height) + 1


def main():
    print("ПРОВЕРКА СБАЛАНСИРОВАННОСТИ ДЕРЕВА")

    numbers = list(map(int, input("Введите числа: ").split()))

    root = None

    for value in numbers:
        if value == 0:
            break
        root = insert(root, value)

    if check_balance(root) != -1:
        print("YES")
    else:
        print("NO")


if __name__ == "__main__":
    main()
