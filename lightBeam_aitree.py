"""
You are a DJ at a party. You have to play songs in pairs. You can pair songs only if the sum of their durations is a multiple of 60.
You are given the duration of songs in an array. Write a program to output the total number of pairs that can be made.
eg. if array is [35, 15, 25, 45, 60] then answer is 2 since only pairs possible are (35, 25) and (15, 45)

[35, 15, 15, 25, 45, 60] -> (35, 25), (15, 45), (15, 45)
"""
from collections import defaultdict
def f(arr):
    modulo_arr = [x % 60 for x in arr]
    seen_nums_to_indices = defaultdict(list)
    result = []
    for i, x in enumerate(modulo_arr):
        remaining_num = 60 - x
        for index in seen_nums_to_indices[remaining_num]:
            result.append((arr[index], arr[i]))
        seen_nums_to_indices[x].append(i)
    return result

# print(f([35, 15, 15, 25, 45, 60]))
print(f([35, 15, 25, 45, 60, 105, 30, 30, 150]))
