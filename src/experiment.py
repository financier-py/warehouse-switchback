import random
from statistics import mean, stdev

from batching import by_deadline, greedy
from orders import make_orders, make_slots
from sim import run, run_ab

OLD = ("old", by_deadline)
NEW = ("new", greedy)
SHIFT = 480
WAVE = 15
SHIFTS = 40
slots = make_slots()


def metrics(rows, name, keep=lambda t: True):
    n = w = late = 0
    for formed, algo, cnt, minutes, lt in rows:
        if algo == name and keep(formed):
            n, w, late = n + cnt, w + minutes, late + lt
    return w / n, late / n


def effect(new, old):
    # дельта минут работы на заказ (%) и доли опоздавших (п.п.)
    return 100 * (new[0] / old[0] - 1), 100 * (new[1] - old[1])


def switchback(orders, slot, seed, burn=0):
    # слоты поровну делим между алгоритмами в случайном порядке
    k = SHIFT // slot
    schedule = [OLD, NEW] * (k // 2)
    random.Random(seed).shuffle(schedule)
    idx = lambda t: min((t - WAVE) // slot, k - 1)
    rows = run(orders, lambda t: schedule[idx(t)])

    # первые burn минут после смены алгоритма выкидываем, пока разбирается чужая очередь
    def keep(t):
        j = idx(t)
        switched = j > 0 and schedule[j] != schedule[j - 1]
        return not switched or (t - WAVE) % slot >= burn

    return effect(metrics(rows, "new", keep), metrics(rows, "old", keep))


DESIGNS = ["истина", "A/B", "по сменам", "switchback 15", "switchback 60", "switchback 120",
           "switchback 60, без 30 мин после смены"]


def collect():
    res = {d: [] for d in DESIGNS}
    base = {"истина": [], "A/B": []}
    whole = []
    for seed in range(SHIFTS):
        orders = make_orders(1300, slots, seed=seed)
        old = metrics(run(orders, lambda t: OLD), "old")
        new = metrics(run(orders, lambda t: NEW), "new")
        res["истина"].append(effect(new, old))
        base["истина"].append(100 * old[1])
        whole.append((old, new))

        ab = run_ab(orders, OLD, NEW, seed=seed + 1000)
        res["A/B"].append(effect(metrics(ab, "new"), metrics(ab, "old")))
        base["A/B"].append(100 * metrics(ab, "old")[1])
        for slot in (15, 60, 120):
            res[f"switchback {slot}"].append(switchback(orders, slot, seed + 1000))
        res["switchback 60, без 30 мин после смены"].append(switchback(orders, 60, seed + 1000, burn=30))

    # по сменам: в каждой паре смен одна целиком на старом алгоритме, другая на новом
    rnd = random.Random(1)
    for j in range(0, SHIFTS, 2):
        a, b = (j, j + 1) if rnd.random() < 0.5 else (j + 1, j)
        res["по сменам"].append(effect(whole[b][1], whole[a][0]))
    return res, base


if __name__ == "__main__":
    res, base = collect()
    print("среднее по 40 сменам +- разброс между сменами (для 'по сменам' - по 20 парам)\n")
    print(f"{'дизайн':>38} {'работа на заказ, %':>20} {'опоздания, п.п.':>18}")
    for d in DESIGNS:
        work = [r[0] for r in res[d]]
        late = [r[1] for r in res[d]]
        print(f"{d:>38} {mean(work):>11.1f} +- {stdev(work):<5.1f} {mean(late):>10.1f} +- {stdev(late):<5.1f}")
    print(f"\nдоля опозданий у старого алгоритма: весь склад {mean(base['истина']):.1f}%, половина в A/B {mean(base['A/B']):.1f}%")
