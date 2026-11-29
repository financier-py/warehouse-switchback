from warehouse import SETUP_M, sshape


def one_by_one(pool, cap):
    return [[o] for o in pool]


def by_deadline(pool, cap):
    batches, cur, size = [], [], 0
    for o in sorted(pool, key=lambda o: o.deadline):
        if cur and (size + len(o.items) > cap or o.deadline != cur[0].deadline):
            batches.append(cur)
            cur, size = [], 0
        cur.append(o)
        size += len(o.items)
    if cur:
        batches.append(cur)
    return batches


def greedy(pool, cap):
    # берем самый срочный заказ и добавляем к нему те, что меньше всего удлиняют маршрут,
    # пока это дешевле, чем отдельная ходка. маршрут оцениваем через s-shape,
    # best_route на каждого кандидата слишком медленный. в один батч только заказы на одну машину
    left = sorted(pool, key=lambda o: o.deadline)
    batches = []
    while left:
        seed = left.pop(0)
        batch, picks = [seed], list(seed.items)
        while True:
            base = sshape(picks)
            best, best_add = None, float("inf")
            for o in left:
                if o.deadline != seed.deadline or len(picks) + len(o.items) > cap:
                    continue
                add = sshape(picks + o.items) - base
                if add < best_add and add < sshape(o.items) + SETUP_M:
                    best, best_add = o, add
            if best is None:
                break
            batch.append(best)
            picks += best.items
            left.remove(best)
        batches.append(batch)
    return batches
