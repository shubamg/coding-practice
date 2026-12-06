"""
You’re given up to 100,000 log entries (timestamp, service), sorted by timestamp in seconds, and a positive integer W.
A window can start at any entry’s timestamp t and includes entries from t up to but not including t + W.
Return the start time of the window containing the most distinct services, along with that count.
Break ties by choosing the earliest start.
At least one entry is guaranteed; timestamps may repeat.
Example: [(1, api), (2, db), (4, api), (6, queue), (7, cache)], W = 4 → (4, 3).
"""
from collections import deque


def solve(events, W):
    assert W > 0
    # there exists a maximal window which starts at an event's ts"
    d = deque()
    service_to_count = {}
    max_distinct_services = 0
    window_start = None
    for event in reversed(events):
        ts = event[0]
        service = event[1]
        d.appendleft(event)
        if service not in service_to_count:
            service_to_count[service] = 0
        service_to_count[service] += 1
        while d[-1][0] >= (ts + W):
            service_to_count[d[-1][1]] -= 1
            if service_to_count[d[-1][1]] == 0:
                del service_to_count[d[-1][1]]
            d.pop()
        if len(service_to_count) >= max_distinct_services:
            window_start = ts
            max_distinct_services = len(service_to_count)
    return window_start, max_distinct_services

def solve2(events, W):
    assert W > 0
    # there exists a maximal window which starts at an event's ts"
    d = deque()
    service_to_count = {}
    max_distinct_services = 0
    window_start = None
    for event in events:
        ts = event[0]
        service = event[1]
        d.append(event)
        if service not in service_to_count:
            service_to_count[service] = 0
        service_to_count[service] += 1
        while d[0][0] <= (ts  - W):
            service_to_count[d[0][1]] -= 1
            if service_to_count[d[0][1]] == 0:
                del service_to_count[d[0][1]]
            d.popleft()
        if len(service_to_count) > max_distinct_services:
            window_start = max(0, ts + 1 - W)
            # window_start = ts + 1 - W
            max_distinct_services = len(service_to_count)
    return window_start, max_distinct_services


"""
dry_run
    d = deque()
    service_to_count = {}
    max_distinct_services = 0
    window_start = None
    events = [(1, "api"), (2, "db"), (4, "api"), (6, "queue"), (7, "cache")]
    W = 4
    --------------------
    event = (7, cache)
    ts = 7
    service = cache
    d = [(7, cache)]
    service_to_count = {cache: 1}
    d[-1] = (7, cache)
    ts + W = 7 + 4 = 11
    7 >= 11 is false
    len(service_to_count) = 1
    window_start = 7
    max_distinct_services = 1
    --------------------------
    event = (6, queue)
    ts = 6
    service = queue
    d = [(6, queue), (7, cache)]
    service_to_count = {queue: 1, cache: 1}
    d[-1] = (7, cache)
    d[-1][0] = 7 >= (6 + 4) is false
    len(service_to_count) = 2 >= max_distinct_services = 1
    window_start = 6
    max_distinct_services = 2
    ----------------------------
    event = (4, "api")
    ts = 4
    service = api
    d = [(4, "api"), (6, queue), (7, cache)]
    service_to_count = {queue: 1, cache: 1, api: 1}
    d[-1] = (7, cache)
    d[-1][0] = 7 >= (4 + 4) is false 
    len(service_to_count) = 3
    window_start = 4
    max_distinct_services = 3
    ---------------------------------
    event = (2, db)
    ts = 2
    service = db
    d = [(2, db), (4, "api"), (6, queue), (7, cache)]
    service_to_count = {queue: 1, cache: 1, api: 1, db: 1}
    d[-1] = (7, cache)
    d[-1][0] = 7 >= (2 + 4) is True
    service_to_count = {queue: 1, api: 1, db: 1}
    d = [(2, db), (4, "api"), (6, queue)]
    d[-1] = (6, queue)
    d[-1][0] = 6 >= (2 + 4) is True
    service_to_count = {api: 1, db: 1}
    d = [(2, db), (4, "api")]
    d[-1] = (4, api)
    d[-1][0] = 4 >= (2 + 4) is False
    len(service_to_count) = 2 >= max_distinct_services = 3 is False
    -------------------------------
    event = (1, api)
    ts = 1
    service = api
    d = [(1, api), (2, db), (4, "api")]
    service_to_count = {api: 2, db: 1}
    d[-1] = (4, api)
    d[-1][0] = 4 >= (1 + 4) is False
    len(service_to_count) = 2 >= max_distinct_services = 3 is False
    ---------------------------
    return 4, 3
"""

"""
bug:
there exists case
(100, api), (104, queue)
W = 3
then window by this algo is [100, 104) with count = 1
However, the correct answer is [97, 101) with count = 1
"""






def test1():
    events = [(1, "api"), (2, "db"), (4, "api"), (6, "queue"), (7, "cache")]
    print(solve(events, 4))
    print(solve2(events, 4))

def test2():
    events = [(100, "api"), (106, "queue")]
    print(solve(events, 6))
    print(solve2(events, 6))

def test3():
    events = [(6, "api")]
    print(solve(events, 10))
    print(solve2(events, 10))


test1()
test2()
test3()

