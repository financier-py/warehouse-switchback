import random
from dataclasses import dataclass

from warehouse import dist


@dataclass
class Order:
    id: int
    items: list
    arrival: float
    deadline: float


def make_slots(aisles=10, D=30):
    # ячейки в порядке удаления от депо
    cells = [(a, y) for a in range(aisles) for y in range(1, D + 1)]
    return sorted(cells, key=lambda c: dist((0, 0), c))


def make_orders(n, slots, trucks=(120, 240, 360, 480), seed=0):
    rnd = random.Random(seed)
    # спрос примерно по Ципфу. ячейки идут от депо, так что ходовые товары лежат ближе.
    # один товар может попасться в заказе дважды, это просто две штуки
    weights = [1 / (i + 1) ** 0.8 for i in range(len(slots))]
    raw = []
    for _ in range(n):
        arrival = rnd.uniform(0, trucks[-1] - 60)
        # заказ уезжает первой машиной, к которой его успевают собрать (нужен хотя бы час)
        deadline = next(t for t in trucks if t >= arrival + 60)
        k = rnd.choice([1, 1, 1, 2, 2, 3, 4])
        items = [slots[j] for j in rnd.choices(range(len(slots)), weights, k=k)]
        raw.append((arrival, deadline, items))
    raw.sort(key=lambda r: r[0])
    return [Order(i, items, arrival, deadline) for i, (arrival, deadline, items) in enumerate(raw)]
