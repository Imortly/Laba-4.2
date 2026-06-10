


class Node:
    def __init__(self, data: int):
        self.data = data
        self.next: "Node | None" = None


class CircularLinkedList:
    def __init__(self):
        self.head: Node | None = None

    # ------------------------------------------------------------------ #
    #  Вспомогательные                                                     #
    # ------------------------------------------------------------------ #

    def _size(self) -> int:
        if self.head is None:
            return 0
        count, cur = 1, self.head.next
        while cur is not self.head:
            count += 1
            cur = cur.next
        return count

    def _node_at(self, pos: int) -> Node:
        """Возвращает узел по 1-based позиции или бросает IndexError."""
        size = self._size()
        if size == 0:
            raise IndexError("Список пуст")
        if pos < 1 or pos > size:
            raise IndexError(f"Позиция {pos} вне диапазона [1, {size}]")
        cur = self.head
        for _ in range(pos - 1):
            cur = cur.next
        return cur

    # ------------------------------------------------------------------ #
    #  Публичный API                                                       #
    # ------------------------------------------------------------------ #

    def clear(self) -> None:
        """Очистить список."""
        self.head = None

    def insert(self, pos: int, value: int) -> None:
        """Вставить элемент value перед узлом на позиции pos (1-based).
        Если pos > size, вставляет в конец."""
        new_node = Node(value)
        if self.head is None:
            self.head = new_node
            new_node.next = self.head
            return

        size = self._size()
        # Вставка в начало
        if pos <= 1:
            last = self.head
            while last.next is not self.head:
                last = last.next
            new_node.next = self.head
            last.next = new_node
            self.head = new_node
            return

        # Вставка после (pos-1)-го узла
        insert_after = min(pos - 1, size)
        prev = self.head
        for _ in range(insert_after - 1):
            prev = prev.next
        new_node.next = prev.next
        prev.next = new_node

    def get(self, pos: int) -> int:
        """Прочитать элемент по 1-based позиции."""
        return self._node_at(pos).data

    def delete(self, pos: int) -> int:
        """Удалить элемент по 1-based позиции; вернуть его значение."""
        size = self._size()
        if size == 0:
            raise IndexError("Список пуст")
        if pos < 1 or pos > size:
            raise IndexError(f"Позиция {pos} вне диапазона [1, {size}]")

        if size == 1:
            val = self.head.data
            self.head = None
            return val

        if pos == 1:
            last = self.head
            while last.next is not self.head:
                last = last.next
            val = self.head.data
            last.next = self.head.next
            self.head = self.head.next
            return val

        prev = self.head
        for _ in range(pos - 2):
            prev = prev.next
        target = prev.next
        val = target.data
        prev.next = target.next
        return val

    def to_list(self) -> list[int]:
        """Вернуть все элементы как обычный Python-список."""
        if self.head is None:
            return []
        result, cur = [self.head.data], self.head.next
        while cur is not self.head:
            result.append(cur.data)
            cur = cur.next
        return result

    def fill_random(self, n: int, lo: int, hi: int) -> None:
        """Добавить n случайных элементов в диапазоне [lo, hi] в конец."""
        import random
        size = self._size()
        for _ in range(n):
            size += 1
            self.insert(size, random.randint(lo, hi))
