import sched
import threading
import time

scheduler = sched.scheduler(time.time, time.sleep)


def actual_work(s):
    print(time.ctime(), s)


def schedule_periodically(count, interval, func, func_args=None):
    if func_args is None:
        func_args = []
    print(count)
    func(*func_args)
    threading.Timer(interval, schedule_periodically, [count + 1, interval, func, func_args]).start()


schedule_periodically(1, 1, actual_work, ['yo'])
