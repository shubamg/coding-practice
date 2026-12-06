from dataclasses import dataclass
from enum import Enum
from collections import deque
DEBUG = True

class Player(Enum):
    MOUSE = 1
    CAT = 2

    def compliment(self):
        return Player.CAT if self is Player.MOUSE else Player.MOUSE


@dataclass(frozen=True)  # frozen=True makes it immutable and hashable
class StateNode:
    turn_pos: int
    non_turn_pos: int
    turn: Player

    def is_valid(self):
        cat_pos = (self.turn_pos if self.turn == Player.CAT else self.non_turn_pos)
        return cat_pos != 0 

    def __repr__(self):
        mouse_pos = self.turn_pos if self.turn is Player.MOUSE else self.non_turn_pos
        cat_pos = self.turn_pos if self.turn is Player.CAT else self.non_turn_pos
        mouse_mark = '*' if self.turn is Player.MOUSE else ''
        cat_mark = '*' if self.turn is Player.CAT else ''
        return f"(M:{mouse_pos}{mouse_mark}, C:{cat_pos}{cat_mark})"


@dataclass  # frozen=True makes it immutable and hashable
class NodeState:
    wins: dict[Player, set[StateNode]]
    total: int
    node: StateNode

    def add_win(self, u, winning_player):
        self.wins[winning_player].add(u)

    def who_won(self):
        turn = self.node.turn
        if self.wins[turn]:
            return turn
        if sum(map(len, self.wins.values())) < self.total:
            return None
        return turn.compliment()

    def __repr__(self):
        return f"{self.wins=}, {self.total=}, {self.node.turn=}, winner={self.who_won()}"





def in_adj(state_node: StateNode) -> list[StateNode]:
    l = [StateNode(turn_pos=bn, non_turn_pos=state_node.turn_pos, turn=state_node.turn.compliment()) for bn in base_adj[state_node.non_turn_pos]]
    return [x for x in l if x.is_valid()]


def out_adj(state_node: StateNode) -> list[StateNode]:
    l = [StateNode(turn_pos=state_node.non_turn_pos, non_turn_pos=bn, turn=state_node.turn.compliment()) for bn in base_adj[state_node.turn_pos]]
    return [x for x in l if x.is_valid()]

def add_win(v: StateNode, u, winning_player: Player):
    state_node_to_state[v].add_win(u, winning_player)

def init_state_if_needed(v: StateNode):
    if v in state_node_to_state:
        return
    # if DEBUG:
    #     print(f"out_adj({v}) = {out_adj(v)}")
    state_node_to_state[v] = NodeState({p:set() for p in Player}, len(out_adj(v)), v)
    if DEBUG:
        print(f"Init state at {v} to {state_node_to_state[v]}")

def who_won_at(v: StateNode):
    return state_node_to_state[v].who_won()


s = StateNode(turn_pos = 1, non_turn_pos = 2, turn=Player.MOUSE)

def init(graph):
    global base_adj
    global q
    global completed_nodes_to_winner
    global state_node_to_state
    q = deque()
    base_adj = graph
    completed_nodes_to_winner = {}
    state_node_to_state = {}
    max_node = max(len(graph) - 1, max([max(_l) if _l else -math.inf for _l in graph]))
    cat_won_nodes = [StateNode(turn=p, turn_pos=x, non_turn_pos=x) for x in range(1, max_node + 1) for p in Player]
    mouse_won_nodes = [StateNode(turn=Player.CAT, turn_pos=x, non_turn_pos=0) for x in range(1, max_node + 1)] + [StateNode(turn=Player.MOUSE, turn_pos=0, non_turn_pos=x) for x in range(1, max_node + 1)]
    for cwn in cat_won_nodes:
        q.append(cwn)
        completed_nodes_to_winner[cwn] = Player.CAT
    for mwn in mouse_won_nodes:
        q.append(mwn)
        completed_nodes_to_winner[mwn] = Player.MOUSE
    if DEBUG:
        print(f"{q=}")




class Solution:
    def catMouseGame(self, graph: list[list[int]]) -> int:
        global q
        global completed_nodes_to_winner
        init(graph)

        while q:
            u = q.popleft()
            if DEBUG:
                print(f"Popped {u} from queue")
            for v in in_adj(u):
                if DEBUG:
                    print(f"Found {v} in in_adj to {u}")
                init_state_if_needed(v)
                if who_won_at(v) is not None:
                    if DEBUG:
                        print(f"{v=} was already won. Ignoring state update.")
                    continue

                add_win(v, u, completed_nodes_to_winner[u])
                if DEBUG:
                    print(f"Added win to {completed_nodes_to_winner[u]} from {u=} -> {v=}")
                v_win = who_won_at(v)
                if v_win is not None:
                    if DEBUG:
                        print(f"Finally: {v_win} won at {v=}")
                    q.append(v)
                    completed_nodes_to_winner[v] = v_win
                elif DEBUG:
                    print(f"{v=} still undecided. state={state_node_to_state[v]}")
        if DEBUG:
            print(f"{s=}\n{state_node_to_state=}")
        if s not in completed_nodes_to_winner:
            return 0
        return 1 if completed_nodes_to_winner[s] == Player.MOUSE else 2
 

s=Solution().catMouseGame([[2,5],[3],[0,4,5],[1,4,5],[2,3],[0,2,3]])