class Node:
    def __init__(self, val: int = None):
        self.val = val
        self.prev = None
        self.next = None

    def __str__(self):
        return str(self.val)


class DoublyLinkedList:
    def __init__(self):
        self.head: Node = None
        self.tail: Node = None


    def insert(self, prev: Node, node: Node) -> None:
        if not node:
            return
        if prev:
            _next = prev.next
            if _next:
                _next.prev, node.next = node, _next
            else:
                self.tail = node
            prev.next, node.prev = node, prev
        else: # Insert at beginning
            if self.head:
                self.head.prev, node.next = node, self.head.next
            else:
                self.head = node
                self.tail = node


    def delete(self, node: Node) -> None:
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

    def __str__(self) -> str:
        s = []
        ptr = self.head
        while ptr:
            s.append(ptr.val)
            ptr = ptr.next
        return str(s)


    def get_head(self):
        return self.head

    def get_tail(self):
        return self.tail
