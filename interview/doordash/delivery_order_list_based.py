from typing import List
import heapq

from doordash.doubly_linked_list import DoublyLinkedList, Node

class HeapNode:
    def __init__(self, node:Node):
        self.node = node

    def __lt__(self, other):
        return self.node.val < other.node.val

def is_eligible(node: Node) -> bool:
    if not node:
        return False
    if node.prev and node.prev.val > node.val:
        return False
    if node.next and node.next.val > node.val:
        return False
    return True

def order_deliveries(order_ids: List[int]) -> List[int]:
    dll = DoublyLinkedList()
    result = []
    heap = []
    for _id in order_ids:
        dll.insert(dll.get_tail(), Node(_id))
    ptr = dll.get_head()
    while ptr:
        if is_eligible(ptr):
            heapq.heappush(heap, HeapNode(ptr))
        ptr = ptr.next
    while len(result) < len(order_ids): # Non empty
        min_node = heapq.heappop(heap)
        result.append(min_node.node.val)
        nbrs = [min_node.node.prev, min_node.node.next]
        dll.delete(min_node.node)
        for nbr in nbrs:
            if is_eligible(nbr):
                heapq.heappush(heap, HeapNode(nbr))
    return result

assert [4, 5, 3, 2, 1] == order_deliveries([3, 5, 2, 4, 1])
