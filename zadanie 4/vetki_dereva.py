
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


def find_one_child_nodes(root):
    if root is None:
        return []

    result = []
    stack = [root]

    while stack:
        node = stack.pop()

        # Проверяем, есть ли ровно один ребёнок
        if (node.left is None) != (node.right is None):
            result.append(node.value)

        if node.left:
            stack.append(node.left)

        if node.right:
            stack.append(node.right)

    return sorted(result)


def main():
    print("ВЫВЕСТИ ВЕТКИ ДВОИЧНОГО ДЕРЕВА")

    numbers = list(map(int, input("Введите числа: ").split()))

    root = None

    for value in numbers:
        if value == 0:
            break
        root = insert(root, value)

    result = find_one_child_nodes(root)

    for value in result:
        print(value)


if __name__ == "__main__":
    main()