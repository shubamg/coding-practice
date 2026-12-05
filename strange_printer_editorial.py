import itertools
import string
from collections import defaultdict
from random import choices


class Solution:
    def strangePrinter(self, s: str) -> int:
        # Preprocess the string to remove consecutive duplicate characters
        s = "".join(char for char, _ in itertools.groupby(s))
        n = len(s)
        # print(f"{n=}")

        # min_turns[i][j] represents the minimum number of turns to print s[i] to s[j]
        min_turns = [[(0, None)] * n for _ in range(n)]

        # Initialize base case
        for i in range(n):
            # It takes 1 turn to print a single character
            min_turns[i][i] = (1, None)

        # Fill the dp table
        for length in range(2, n + 1):
            for start in range(n - length + 1):
                end = start + length - 1

                # Initialize with worst case: print each character separately
                min_turns[start][end] = (length, None)

                # Try all possible splits and find the minimum
                for split in range(length - 1):
                    total_turns = (
                        min_turns[start][start + split][0]
                        + min_turns[start + split + 1][end][0]
                    )

                    # If the characters at the split and end match, we can save one turn
                    if s[start + split] == s[end]:
                        total_turns -= 1

                    if total_turns < min_turns[start][end][0]:
                        min_turns[start][end] = (total_turns, split)

        # Return the minimum turns needed to print the entire string
        print('\n'.join([str(i) + ":" + str(s) for i, s in enumerate(min_turns)]))
        return min_turns[0][n - 1] if n > 0 else 0

    def myStrangePrinter(self, s: str) -> int:
        color_to_indices = defaultdict(list)
        index_to_color_index = [None] * len(s)
        for i, c in enumerate(s):
            color_to_indices[c].append(i)
            index_to_color_index[i] = len(color_to_indices[c]) - 1

        print(f"{s=}, {color_to_indices=}, \n, {index_to_color_index=}")
        dp = [[None for j in range(len(s) - i + 1)] for i in range(len(s) + 1)]

        def solve(st, e, depth):
            print(' ' * depth * 4, f"Begin solve[{st}][{e}]")
            len_ = e - st
            if len_ <= 0:
                print(' ' * depth * 4, f"solve[{st}][{e}]] returns 0")
                return 0
            if dp[len_][st] is not None:
                print(' ' * depth * 4, f"solve[{st}][{e}]] returns {dp[len_][st]}")
                return dp[len_][st]
            color = s[st]
            dp[len_][st] = 1 + solve(st + 1, e, depth + 1)

            right_color_index = index_to_color_index[st] + 1
            in_answer = 0
            while right_color_index < len(color_to_indices[color]) and color_to_indices[color][right_color_index] < e:
                print(' ' * depth * 4, f"Calling solve({color_to_indices[color][right_color_index - 1] + 1}, {color_to_indices[c][right_color_index]}) to get in_answer")
                in_answer += solve(color_to_indices[color][right_color_index - 1] + 1,
                                   color_to_indices[color][right_color_index], depth + 1)
                print(' ' * depth * 4, f"Calling solve({color_to_indices[color][right_color_index] + 1}, {e}) to get out_answer")
                out_answer = solve(color_to_indices[color][right_color_index] + 1, e, depth + 1)
                answer = 1 + in_answer + out_answer
                dp[len_][st] = min(dp[len_][st], answer)
                print(' ' * depth * 4, f"{st=}, {e=}, {len_=}, {color=}, {right_color_index=}, {in_answer=}, {out_answer=}, {answer=}, dp[{len_}][{st}]={dp[len_][st]}")
                right_color_index += 1
            print(' ' * depth * 4, f"solve[{st}][{e}]] returns {dp[len_][st]}")
            return dp[len_][st]

        solve(0, len(s), 0)
        print('\n'.join([str(i) + ":" + str(s) for i, s in enumerate(dp)]))
        return solve(0, len(s), 0)

    def same(self, s):
        return self.strangePrinter(s) == self.myStrangePrinter(s)

if __name__ == "__main__":
    solver = Solution()
    # i = 1000
    # N = 5
    # found = False
    # while not found:
    #     for i in range(10000):
    #         s = ''.join(choices(string.ascii_lowercase[:3], k=N))
    #         if solver.same(s):
    #             continue
    #         else:
    #             print(s)
    #             found = True
    #             break
    fail_s = "baddcbcaab"
    # fail_s = "babab"

    print(solver.strangePrinter(fail_s))
    print(solver.myStrangePrinter(fail_s))


    # print(solver.same())
