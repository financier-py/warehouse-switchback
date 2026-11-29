from itertools import combinations

# проходы с шагом w: x = aisle * w, ячейки в проходе y = 1..D.
# поперечные коридоры спереди (y = 0) и сзади (y = D + 1), депо в (0, 0)

SPEED = 60     # м/мин
SETUP = 1.5    # мин, чтобы взять тележку и сдать ее на упаковке
SETUP_M = SETUP * SPEED


def dist(a, b, w=3, D=30):
    (a1, y1), (a2, y2) = a, b
    if a1 == a2:
        return abs(y1 - y2)
    front = y1 + y2
    back = 2 * (D + 1) - y1 - y2
    return abs(a1 - a2) * w + min(front, back)


def sshape(picks, w=3, D=30):
    # каждый непустой проход идем насквозь, а если их нечетное число,
    # в последний заходим только до самой дальней ячейки
    if not picks:
        return 0
    deep = {}
    for a, y in picks:
        deep[a] = max(deep.get(a, 0), y)
    aisles = sorted(deep)
    k = len(aisles)
    length = 2 * aisles[-1] * w
    if k % 2 == 0:
        return length + k * (D + 1)
    return length + (k - 1) * (D + 1) + 2 * deep[aisles[-1]]


def best_route(picks, w=3, D=30):
    # точный обход, Хелд-Карп. O(2^n * n^2), на 8-10 товаров считается быстро
    pts = [(0, 0)] + sorted(set(picks))
    n = len(pts)
    if n == 1:
        return 0
    d = [[dist(p, q, w, D) for q in pts] for p in pts]

    # dp[mask, j] - кратчайший путь из депо через ячейки mask, заканчивающийся в j
    dp = {(1 << j, j): d[0][j] for j in range(1, n)}
    for size in range(2, n):
        for sub in combinations(range(1, n), size):
            mask = sum(1 << j for j in sub)
            for j in sub:
                prev = mask ^ (1 << j)
                dp[mask, j] = min(dp[prev, i] + d[i][j] for i in sub if i != j)

    full = (1 << n) - 2
    return min(dp[full, j] + d[j][0] for j in range(1, n))
