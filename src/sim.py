import heapq
import random

from warehouse import SETUP, SPEED, best_route


def work(batch, pick_time):
    items = [p for o in batch for p in o.items]
    return SETUP + best_route(items) / SPEED + len(items) * pick_time


def run(orders, plan, cap=8, pickers=4, wave=15, pick_time=0.25):
    # plan(t) возвращает (имя, метод батчинга) для волны, закрывающейся в t.
    # очередь и сборщики общие, так что хвост очереди после одного алгоритма достается другому.
    # на каждый батч одна строка: (волна, алгоритм, заказов, минут работы, опоздало)
    free = [0.0] * pickers
    queue, seq, rows = [], 0, []
    i, t = 0, wave
    while i < len(orders) or queue:
        pool = []
        while i < len(orders) and orders[i].arrival <= t:
            pool.append(orders[i])
            i += 1
        name, method = plan(t)
        for b in method(pool, cap):
            heapq.heappush(queue, (min(o.deadline for o in b), seq, t, name, b))
            seq += 1
        arrived = i == len(orders)
        while queue and (arrived or free[0] < t + wave):
            _, _, formed, algo, b = heapq.heappop(queue)
            w = work(b, pick_time)
            end = max(heapq.heappop(free), t) + w
            heapq.heappush(free, end)
            rows.append((formed, algo, len(b), w, sum(end > o.deadline for o in b)))
        t += wave
    return rows


def run_ab(orders, old, new, pickers=4, seed=0, **kw):
    # обычный A/B: заказы случайно делятся пополам на два отдельных склада со своими
    # сборщиками и алгоритмом, поэтому за волну на каждый приходит вдвое меньше заказов
    rnd = random.Random(seed)
    to_old, to_new = [], []
    for o in orders:
        (to_new if rnd.random() < 0.5 else to_old).append(o)
    half = pickers // 2
    return run(to_old, lambda t: old, pickers=half, **kw) + run(to_new, lambda t: new, pickers=half, **kw)
