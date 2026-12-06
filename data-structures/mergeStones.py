class Node:
    id = 0

    def __init__(self, stones_index, stones, cost, val, depth):
        Node.id += 1
        self.id = Node.id
        self.stones_indexes = stones_index
        self.cost = cost
        self.stones = stones
        self.val = val
        self.depth = depth
        self.children = None

    def add_children(self, children):
        self.children = children

    def __str__(self) -> str:
        return f'{self.stones}->{self.val} for ${self.cost}'


class Solution:
    def is_feasible(self):
        return (self.n - 1) % self.k == 0

    def print_state(self):
        for length, start_index_list in enumerate(self.dp):
            if start_index_list:
                for start_index, cost in enumerate(start_index_list):
                    inclusive_end = length + start_index - 1
                    print(
                        f'{length=}, {start_index=}, {inclusive_end=}, stones={self.stones[start_index: inclusive_end + 1]}, {cost=}, first_partition_len={None if not self.first_partition[length] else self.first_partition[length][start_index]}')

    def is_suitable_for_combination(self, length):
        return (length - 1) % self.k == 0

    def generate_tree(self, length: int, start_index: int, depth):
        # print(f'{"#" * spacing}Calling generate_tree({length=}, {start_index=}), {self.first_partition=}')
        nodes = []
        if self.is_suitable_for_combination(length):
            recursive_depth = depth + 1
        else:
            recursive_depth = depth
        if length > 1:
            first_node_length = self.first_partition[length][start_index]
            nodes.extend(self.generate_tree(first_node_length, start_index, recursive_depth))
            new_length = length - first_node_length
            new_start_index = start_index + first_node_length
            if new_length > 0:
                nodes.extend(self.generate_tree(new_length, new_start_index, recursive_depth))
        if not self.is_suitable_for_combination(length):
            return nodes
        end_inclusive = start_index + length - 1
        root = Node((start_index, end_inclusive), self.stones[start_index: end_inclusive + 1],
                    self.dp[length][start_index], sum(self.stones[start_index: end_inclusive + 1]), depth)
        self.nodes.append(root)
        for node in nodes:
            self.edges.append((root.id, node.id))
        root.add_children(nodes)
        return [root]

    def generate_grpahviz(self):
        print("// The output might be pasted at http://magjac.com/graphviz-visual-editor/ to generate graph")
        print("digraph {")
        print(f'Note [label="stones={self.stones}, k={self.k + 1}",shape=note,fillcolor=khaki,style=filled]')
        depth_to_nodes = {}
        # reversed is for graphviz orientation of nodes at a level
        for node in reversed(self.nodes):
            if node.depth not in depth_to_nodes:
                depth_to_nodes[node.depth] = []
            depth_to_nodes[node.depth].append(node)
        nodes_by_depth = sorted(depth_to_nodes.items())
        colors = ["lightgreen", "lightpink"]
        root_id = nodes_by_depth[0][1][0].id
        for depth_and_nodes in nodes_by_depth:
            depth = depth_and_nodes[0]
            nodes = depth_and_nodes[1]
            print(f"subgraph cluster_{depth}", "{")
            for node in nodes:
                print(f'{node.id} [label="{node}"]')
            print("style=filled;")
            print(f"color={colors[depth % len(colors)]};")
            print("}")
        print(f'Note -> {root_id} [style=invis]')
        for edge in self.edges:
            print(f'{edge[0]} -> {edge[1]}')
        print("}")

    def mergeStones(self, _stones: List[int], _k: int) -> int:
        assert _k > 1
        self.stones = _stones
        self.n = len(self.stones)
        self.k = _k - 1
        if not self.is_feasible():
            return -1
        self.inf = sum(self.stones) * (self.n + 1)
        """
        dp: (length, start_index) -> Min cost to combine this into minimum number of pile possible
        """
        self.dp = []
        cummulative_sums = [self.stones[0]]
        for stone in self.stones[1:]:
            cummulative_sums.append(stone + cummulative_sums[-1])
        self.dp.append(None)  # length = 0
        self.dp.append([0 for start_index in range(self.n)])  # length = 1
        self.first_partition = []
        self.first_partition.append(None)  # length = 0
        self.first_partition.append(None)  # length = 1
        self.nodes = []
        self.edges = []
        for length in range(2, self.n + 1):
            dp_at_length = []
            self.dp.append(dp_at_length)
            first_partition_at_len = []
            self.first_partition.append(first_partition_at_len)
            # max_num_partitions <= length
            for start in range(self.n - length + 1):
                end = start + length
                """
                (q_1*k + 1) + ... + (q_(num_partitions)* k + 1) = length
                => q_sum * k + num_partitions = length
                => length % k == num_partitions
                """
                min_cost = self.inf
                min_first_partition = None
                for first_partition_len in range(1, length, self.k):
                    remaining_len = length - first_partition_len
                    next_start = start + first_partition_len
                    min_cost_candidate = self.dp[first_partition_len][start] + self.dp[remaining_len][next_start]
                    if min_cost > min_cost_candidate:
                        min_cost = min_cost_candidate
                        min_first_partition = first_partition_len
                dp_at_length.append(min_cost)
                first_partition_at_len.append(min_first_partition)
                if self.is_suitable_for_combination(length):
                    dp_at_length[start] += (
                                cummulative_sums[end - 1] - (0 if start == 0 else cummulative_sums[start - 1]))
        # self.print_state()
        self.generate_tree(self.n, 0, 0)
        self.generate_grpahviz()
        return self.dp[self.n][0]


Solution().mergeStones(
    [21, 14, 99, 40, 2, 1, 96, 3, 22, 14, 21, 82, 9, 11, 68, 11, 13, 81, 85, 76, 46, 87, 92, 40, 20, 26, 67, 4, 94, 39,
     76, 38, 17, 60, 7, 59, 93, 78, 9, 60, 28, 18, 19, 19, 67, 64, 86, 64, 28, 63, 54, 68, 88, 65, 5, 15, 85, 30, 89,
     101, 60, 18, 53, 15, 34, 98, 69, 3, 39, 56, 95, 89, 40, 38, 3, 38, 83, 12, 35, 77, 50, 39, 33, 30, 69, 101, 66, 52,
     24, 74, 27, 61, 53, 16, 3, 18, 91, 100, 4, 3, 44, 31, 6, 35, 96, 12, 43, 79, 44, 3, 26, 81, 15, 85, 29, 77, 70, 92,
     9, 87, 37, 86, 29, 61, 1, 98, 34, 80, 95, 4, 74, 101, 18, 16, 22, 89, 57, 94, 65, 21, 73, 46, 66, 87, 59, 92, 62,
     98, 64, 75, 91, 94, 5, 30, 19, 75, 2, 47, 97, 58, 64, 6, 46, 11, 68, 59, 88, 101, 101, 34, 75, 93, 64, 58, 47, 18,
     86, 50, 87, 12, 26, 64, 60, 16, 37, 18, 8, 101, 25, 18, 13, 42, 101, 73, 37, 1, 75, 69, 23, 61, 74, 1, 15, 88, 96,
     37, 93, 92, 76, 56, 68, 46, 73, 23, 36, 61, 40, 1, 52, 1, 99, 1, 76, 100, 78, 49, 35, 69, 85, 41, 24, 4, 68, 18,
     81, 75, 93, 92, 35, 10, 68, 52, 25, 32, 13, 53, 100, 84, 56, 2, 32, 56, 54, 84, 99, 11, 26, 47, 92, 60, 45, 88, 37,
     91, 99, 4, 8, 89, 5, 63, 81, 99, 97, 12, 36, 86, 72, 77, 9, 40, 66, 3, 24, 4, 14, 71, 59, 31, 38, 43, 88, 6, 5, 56,
     42, 57, 58, 33, 100, 60, 26, 67, 25, 55, 21, 64, 10, 14, 9, 54, 54, 80, 35, 17, 89, 61, 9, 48, 69, 21, 33, 32, 25,
     28, 83, 45, 90, 71, 43, 16, 87, 28, 87, 13, 101, 11, 28, 32, 93, 48, 56, 9, 73, 54, 86, 92, 7, 62, 8, 54, 92, 2,
     60, 2, 55, 54, 56, 72, 58, 5, 65, 55, 42, 82, 13, 34, 47, 101, 79, 61, 32, 57, 2, 3, 85, 73, 59, 73, 91, 21, 74, 8,
     18, 18, 69, 50, 34, 94, 76, 88, 17, 81, 91, 13, 9, 38, 36, 55, 67, 8, 6, 25, 31, 10, 32, 55, 50, 73, 3, 82, 28, 96,
     24, 43, 53, 77, 76, 48, 60, 19, 72, 84, 15, 13, 31, 25, 95, 72, 18, 48, 62, 34, 92, 98, 35, 64, 2, 26, 79, 34, 53,
     58, 16, 68, 44, 57, 90, 84, 34, 99, 66, 15, 35, 76, 89, 51, 16, 44, 42, 71, 7, 20, 41, 67, 28, 28, 8, 73, 46, 75,
     20, 64, 59, 73, 99, 33, 20, 61, 55, 91, 79, 46, 67, 92, 66, 99, 56, 38, 55, 14, 90, 20, 51, 47, 24, 50, 76, 53, 70,
     70], 2)