from datetime import time as dtime
from datetime import datetime


def is_trading_time(now: datetime | None = None) -> bool:
    now = now or datetime.now()
    if now.weekday() >= 5:
        return False
    t = now.time()
    return (dtime(9, 30) <= t <= dtime(11, 30)) or (dtime(13, 0) <= t <= dtime(15, 0))


def next_open_in(now: datetime | None = None) -> int:
    now = now or datetime.now()
    t = now.time()
    if now.weekday() >= 5:
        return -1
    if t < dtime(9, 30):
        return int((datetime.combine(now.date(), dtime(9, 30)) - now).total_seconds())
    if dtime(11, 30) < t < dtime(13, 0):
        return int((datetime.combine(now.date(), dtime(13, 0)) - now).total_seconds())
    return -1
