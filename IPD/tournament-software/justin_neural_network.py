import random
import numpy as np

COOPERATE, DEFECT = 0, 1

TOTAL_ROUNDS = 200
WINDOW = 3 
HIDDEN = 12
DEPTH = 5 
GAMMA = 0.95 
MIN_SAMPLES = 10
EXPLORE = 0.03 
LR, BATCH, STEPS, MEMORY = 0.15, 24, 4, 150

_PAYOFF = np.array([[3.0, 0.0], [5.0, 1.0]])

class _Brain:
    def __init__(self, me):
        self.me, self.opp = me, 1 - me
        self.seen = 0
        self.opp_hist = []
        self.X, self.y = [], []
        self.rng = np.random.default_rng(42)
        n_in = 2 * WINDOW + 2
        self.W1 = self.rng.normal(0, 0.4, (n_in, HIDDEN))
        self.b1 = np.zeros(HIDDEN)
        self.W2 = self.rng.normal(0, 0.4, HIDDEN)
        self.b2 = -0.8

    def _forward(self, X):
        h = np.tanh(X @ self.W1 + self.b1)
        return h, 1.0 / (1.0 + np.exp(-(h @ self.W2 + self.b2)))

    def _extras(self):
        o = self.opp_hist
        if not o:
            return np.zeros(2)
        return np.array([2 * np.mean(o) - 1, 2 * np.mean(o[-10:]) - 1])

    def _train(self):
        if len(self.X) < 6:
            return
        lo = max(0, len(self.X) - MEMORY)
        X, y = np.array(self.X[lo:]), np.array(self.y[lo:])
        for _ in range(STEPS):
            idx = self.rng.integers(0, len(X), min(BATCH, len(X)))
            idx[0] = len(X) - 1
            xb, yb = X[idx], y[idx]
            h, p = self._forward(xb)
            g = (p - yb) / len(xb)
            gh = np.outer(g, self.W2) * (1 - h ** 2)
            self.W2 -= LR * (h.T @ g + 1e-4 * self.W2)
            self.b2 -= LR * g.sum()
            self.W1 -= LR * (xb.T @ gh + 1e-4 * self.W1)
            self.b1 -= LR * gh.sum(axis=0)

    def observe(self, moves):
        while self.seen < len(moves):
            i = self.seen
            if i >= WINDOW:
                win = [2 * m - 1 for r in moves[i - WINDOW:i] for m in (r[self.me], r[self.opp])]
                self.X.append(np.concatenate([win, self._extras()]))
                self.y.append(float(moves[i][self.opp]))
            self.opp_hist.append(moves[i][self.opp])
            self.seen += 1
            if i >= WINDOW:
                self._train()

    def decide(self, moves):
        n = len(moves)
        if len(self.X) < MIN_SAMPLES:
            if n and moves[-1][self.opp] == DEFECT and random.random() > 0.2:
                return DEFECT
            return COOPERATE

        horizon = DEPTH if TOTAL_ROUNDS is None else min(DEPTH, max(TOTAL_ROUNDS - n, 1))
        extras = self._extras()
        root = np.array([[2 * m - 1 for r in moves[-WINDOW:] for m in (r[self.me], r[self.opp])]], float)
        combos = np.array([[2 * a - 1, 2 * o - 1] for a in (0, 1) for o in (0, 1)], float)

        probs, states = [], root
        for d in range(horizon):
            X = np.hstack([states, np.tile(extras, (len(states), 1))])
            probs.append(self._forward(X)[1])
            if d < horizon - 1:
                nxt = np.repeat(states, 4, axis=0)
                nxt = np.hstack([nxt[:, 2:], np.tile(combos, (len(states), 1))])
                states = nxt

        value = np.zeros(4 ** horizon)
        for d in range(horizon - 1, -1, -1):
            p = probs[d]
            child = value.reshape(len(p), 2, 2)
            q = np.empty((len(p), 2))
            for a in (0, 1):
                q[:, a] = ((1 - p) * (_PAYOFF[a, 0] + GAMMA * child[:, a, 0])
                           + p * (_PAYOFF[a, 1] + GAMMA * child[:, a, 1]))
            value = q.max(axis=1)
        move = DEFECT if q[0, DEFECT] > q[0, COOPERATE] + 1e-9 else COOPERATE
        if move == COOPERATE and horizon > 1 and random.random() < EXPLORE:
            return DEFECT
        return move

_BRAIN = None

def justin(moves: list, strat_idx: int) -> int:
    global _BRAIN
    if _BRAIN is None or len(moves) == 0 or len(moves) < _BRAIN.seen or _BRAIN.me != strat_idx:
        _BRAIN = _Brain(strat_idx)
    _BRAIN.observe(moves)
    return _BRAIN.decide(moves)