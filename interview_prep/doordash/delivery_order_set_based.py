import heapq
from typing import List
from sortedcontainers import SortedList

def get_left_nbr(sorted_seq, key):
    l_nbr_index = sorted_seq.bisect_left(key) - 1
    if 0 <= l_nbr_index < len(sorted_seq):
        # print(f"finding l_nbr_index: {key=}, {sorted_seq=}, {sorted_seq[l_nbr_index]=}")
        return sorted_seq[l_nbr_index]
    return None

def get_right_nbr(sorted_seq, key):
    r_nbr_index = sorted_seq.bisect_right(key)
    if 0 <= r_nbr_index < len(sorted_seq):
        # print(f"finding r_nbr_index: {key=}, {sorted_seq=}, {sorted_seq[r_nbr_index]=}")
        return sorted_seq[r_nbr_index]
    return None

def is_eligible(index, available_indexes, order_ids):
    if index is None:
        return False
    l_nbr_index = get_left_nbr(available_indexes, index)
    r_nbr_index = get_right_nbr(available_indexes, index)
    if l_nbr_index is not None and order_ids[l_nbr_index] > order_ids[index]:
        return False
    if r_nbr_index is not None and order_ids[r_nbr_index] > order_ids[index]:
        return False
    return True

def get_orders(order_ids, indexes):
    return [order_ids[i] for i in indexes]

def order_deliveries(order_ids: List[int]) -> List[int]:
    result = []
    available_indexes = SortedList(range(len(order_ids)))
    eligible_orders = []
    for i in available_indexes:
        if is_eligible(i, available_indexes, order_ids):
            heapq.heappush(eligible_orders, (order_ids[i], i))
    while len(result) < len(order_ids):
        print(f"Eligible orders are {get_orders(order_ids, [j[1] for j in eligible_orders])}")
        v, i = heapq.heappop(eligible_orders)
        result.append(v)
        available_indexes.remove(i)
        print(f"Popped {v} from heap as it is smallest. Remaining orders are {get_orders(order_ids, available_indexes)}")
        nbrs = [get_right_nbr(available_indexes, i), get_left_nbr(available_indexes, i)]
        for nbr in nbrs:
            if is_eligible(nbr, available_indexes, order_ids):
                print(f"Pushing {order_ids[nbr]} into the heap")
                heapq.heappush(eligible_orders, (order_ids[nbr], nbr))
    return result

assert [4, 5, 3, 2, 1] == order_deliveries([3, 5, 2, 4, 1])
