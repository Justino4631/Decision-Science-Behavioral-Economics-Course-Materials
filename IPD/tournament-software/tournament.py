import time
import random
import tkinter as tk
from tkinter import ttk
from itertools import combinations

from student_strategies import (
    true_triple_t, ttts, energetic_sampler, lazy_sampler,
    erin_is_tuff, justunincredible, WSTRATNO2TRUST,
    trust, friendly_revenge, six_seven, six_seven_helper, adaptive_hunter, adaptive_hunter_other, sss
)
import justin_neural_network

COOPERATE, DEFECT = 0, 1
PAYOFF = {(0, 0): (3, 3), (0, 1): (0, 5), (1, 0): (5, 0), (1, 1): (1, 1)}

if callable(justin_neural_network):
    nn_strat = justin_neural_network
else:
    nn_funcs = [
        v for k, v in vars(justin_neural_network).items()
        if callable(v) and not k.startswith("_")
        and getattr(v, "__module__", "") == justin_neural_network.__name__
    ]
    nn_strat = nn_funcs[0] if nn_funcs else getattr(justin_neural_network, "strategy", None)
    if nn_strat:
        nn_strat.__name__ = "justin_neural_network"

STRATEGIES = [
    true_triple_t, ttts, energetic_sampler, lazy_sampler,
    erin_is_tuff, justunincredible, WSTRATNO2TRUST,
    trust, friendly_revenge, six_seven, six_seven_helper, adaptive_hunter,
    adaptive_hunter_other, nn_strat, sss
]

BG, PANEL, CARD, BORDER = "#0b0f19", "#111827", "#1f2937", "#374151"
TEXT, MUTED, ACCENT = "#f3f4f6", "#9ca3af", "#93c5fd"
GREEN, RED, AMBER = "#22c55e", "#ef4444", "#fbbf24"
FONT = "Segoe UI"
FADE_STEPS = 14
HINT = "Hover a cell for details  ·  click to replay moves  ·  Space = step  ·  Enter = play / pause"

def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def blend(a, b, t):
    """Linear blend between two hex colours (t=0 -> a, t=1 -> b)."""
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(_rgb(a), _rgb(b)))

def score_color(score, win):
    ratio = min(max((score - 300) / 500.0, 0.1), 1.0)
    return blend("#064e3b", "#10b981", ratio) if win else blend("#7f1d1d", "#dc2626", ratio)

def short(name, n):
    return name if len(name) <= n else name[:n - 1] + "…"

class Btn(tk.Button):
    def __init__(self, parent, text, bg, hover, command):
        super().__init__(
            parent, text=text, bg=bg, fg="#ffffff", font=(FONT, 10, "bold"), bd=0,
            padx=14, pady=7, cursor="hand2", activeforeground="#ffffff",
            activebackground=hover, disabledforeground="#6b7280", takefocus=0, command=command
        )
        self.base, self.hover = bg, hover
        self.bind("<Enter>", lambda e: self["state"] == "normal" and self.config(bg=self.hover))
        self.bind("<Leave>", lambda e: self.config(bg=self.base))

    def restyle(self, text, bg, hover):
        self.base, self.hover = bg, hover
        self.config(text=text, bg=bg, activebackground=hover)

class MatchDetailWindow(tk.Toplevel):
    BLOCK, GAP, PER_ROW = 11, 3, 50

    def __init__(self, parent, n1, n2, s1, s2, moves):
        super().__init__(parent)
        self.title(f"{n1} vs {n2}")
        self.configure(bg=BG)
        self.geometry("780x460")
        self.minsize(520, 300)
        self.transient(parent)
        self.bind("<Escape>", lambda e: self.destroy())
        head = tk.Frame(self, bg=BG, padx=20, pady=12)
        head.pack(fill=tk.X)
        tk.Label(head, text=f"{n1}   {s1} – {s2}   {n2}", bg=BG, fg=TEXT,
                 font=(FONT, 12, "bold")).pack(side=tk.LEFT)
        legend = tk.Frame(head, bg=BG)
        legend.pack(side=tk.RIGHT)
        for color, label in ((GREEN, "Cooperate"), (RED, "Defect")):
            tk.Label(legend, width=2, bg=color).pack(side=tk.LEFT, padx=(10, 4))
            tk.Label(legend, text=label, bg=BG, fg=MUTED, font=(FONT, 9)).pack(side=tk.LEFT)
        total = max(len(moves), 1)
        c1 = sum(m[0] == COOPERATE for m in moves) / total
        c2 = sum(m[1] == COOPERATE for m in moves) / total
        tk.Label(self, text=f"Cooperation rate:  P1 {c1:.0%}   ·   P2 {c2:.0%}",
                 bg=BG, fg=MUTED, font=(FONT, 9), anchor="w", padx=20).pack(fill=tk.X)
        body = tk.Frame(self, bg=PANEL, padx=10, pady=10)
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=(8, 20))
        canvas = tk.Canvas(body, bg=PANEL, highlightthickness=0)
        sb = ttk.Scrollbar(body, orient=tk.VERTICAL, command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        step, x0, row_h = self.BLOCK + self.GAP, 100, 2 * self.BLOCK + 24
        for i, pair in enumerate(moves):
            r, c = divmod(i, self.PER_ROW)
            x, y = x0 + c * step, 14 + r * row_h
            for k, m in enumerate(pair):
                yy = y + k * (self.BLOCK + 2)
                canvas.create_rectangle(x, yy, x + self.BLOCK, yy + self.BLOCK,
                                        fill=GREEN if m == COOPERATE else RED, outline="")
            if c == 0:
                end = min(i + self.PER_ROW, len(moves))
                canvas.create_text(8, y + self.BLOCK, text=f"R{i + 1}–{end}", fill="#6b7280",
                                   font=(FONT, 8), anchor="w")
                canvas.create_text(x0 - 8, y + 5, text="P1", fill=MUTED, font=(FONT, 8), anchor="e")
                canvas.create_text(x0 - 8, y + self.BLOCK + 7, text="P2", fill=MUTED, font=(FONT, 8), anchor="e")
        canvas.configure(scrollregion=canvas.bbox("all"))

        def wheel(e):
            d = e.delta if e.delta else (120 if e.num == 4 else -120)
            canvas.yview_scroll(-1 if d > 0 else 1, "units")
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            canvas.bind(ev, wheel)

class TournamentEngine:
    def __init__(self, strategies, num_rounds=188, noise=0.1):
        self.strategies = strategies
        self.num_rounds = num_rounds
        self.noise = noise
        self.match_pairs = list(combinations(strategies, 2))
        self.current_idx = 0
        self.match_data = {}
        self.stats = {
            s.__name__: {"totals": 0, "matches": 0, "wins": 0, "ties": 0, "losses": 0}
            for s in strategies
        }

    @property
    def done(self):
        return self.current_idx >= len(self.match_pairs)

    def play_single_match(self, s1, s2):
        moves = []
        for _ in range(self.num_rounds):
            m1, m2 = s1(moves, 0), s2(moves, 1)
            a1 = 1 - m1 if random.random() < self.noise else m1
            a2 = 1 - m2 if random.random() < self.noise else m2
            moves.append((a1, a2))
        p1 = p2 = 0
        for m in moves:
            g1, g2 = PAYOFF[m]
            p1 += g1
            p2 += g2
        return (p1, p2), moves

    def step(self):
        if self.done:
            return None
        s1, s2 = self.match_pairs[self.current_idx]
        self.current_idx += 1
        (p1, p2), moves = self.play_single_match(s1, s2)
        n1, n2 = s1.__name__, s2.__name__
        self.match_data[(n1, n2)] = (p1, p2, moves)
        self.match_data[(n2, n1)] = (p2, p1, [(b, a) for a, b in moves])
        for n, p in ((n1, p1), (n2, p2)):
            self.stats[n]["totals"] += p
            self.stats[n]["matches"] += 1
        if p1 > p2:
            self.stats[n1]["wins"] += 1
            self.stats[n2]["losses"] += 1
        elif p2 > p1:
            self.stats[n2]["wins"] += 1
            self.stats[n1]["losses"] += 1
        else:
            self.stats[n1]["ties"] += 1
            self.stats[n2]["ties"] += 1
        return s1, s2, p1, p2

    def get_leaderboard(self):
        ranked = [
            (n, d["totals"] / d["matches"] if d["matches"] else 0.0, d["wins"], d["ties"], d["losses"])
            for n, d in self.stats.items()
        ]
        ranked.sort(key=lambda x: x[1], reverse=True)
        return ranked

class TournamentUI:
    RANK_TAGS = {1: "top1", 2: "top2", 3: "top3"}

    def __init__(self, root):
        self.root = root
        root.title("IPD Tournament Dashboard")
        root.geometry("1350x780")
        root.minsize(1100, 600)
        root.configure(bg=BG)
        self.engine = TournamentEngine(STRATEGIES)
        self.names = [s.__name__ for s in STRATEGIES]
        self.cells, self.row_hdr, self.col_hdr = {}, {}, {}
        self.fades = {}
        self.prev_rank = {}
        self.animating = self.busy = False
        self._job = self._lb_job = self._fade_job = None
        self._setup_styles()
        self._build_layout()
        root.bind("<space>", lambda e: self.step_once())
        root.bind("<Return>", lambda e: self.toggle_animation())
        self._update_status()
        self._refresh_leaderboard()

    def _setup_styles(self):
        st = ttk.Style()
        st.theme_use("clam")
        st.configure("Treeview", background=PANEL, foreground=TEXT, fieldbackground=PANEL,
                     rowheight=32, font=(FONT, 10), borderwidth=0)
        st.configure("Treeview.Heading", background=CARD, foreground=ACCENT,
                     font=(FONT, 10, "bold"), borderwidth=0, relief="flat")
        st.map("Treeview", background=[("selected", "#2563eb")])
        st.map("Treeview.Heading", background=[("active", BORDER)])
        st.configure("Dark.Horizontal.TProgressbar", troughcolor=CARD, background="#10b981",
                     borderwidth=0, thickness=5)
        st.configure("Dark.Horizontal.TScale", background=PANEL, troughcolor=CARD)

    def _build_layout(self):
        top = tk.Frame(self.root, bg=PANEL, pady=12, padx=24)
        top.pack(fill=tk.X)
        titles = tk.Frame(top, bg=PANEL)
        titles.pack(side=tk.LEFT)
        tk.Label(titles, text="IPD Tournament Dashboard", bg=PANEL, fg="#f9fafb",
                 font=(FONT, 16, "bold")).pack(anchor="w")
        self.status = tk.Label(titles, text="", bg=PANEL, fg=MUTED, font=(FONT, 10))
        self.status.pack(anchor="w")
        controls = tk.Frame(top, bg=PANEL)
        controls.pack(side=tk.RIGHT)
        tk.Label(controls, text="Speed", bg=PANEL, fg=MUTED, font=(FONT, 9)).pack(side=tk.LEFT, padx=(0, 6))
        self.speed = tk.DoubleVar(value=6)
        ttk.Scale(controls, from_=1, to=10, variable=self.speed, length=110,
                  style="Dark.Horizontal.TScale").pack(side=tk.LEFT, padx=(0, 14))
        self.btn_step = Btn(controls, "Step", CARD, BORDER, self.step_once)
        self.btn_play = Btn(controls, "▶ Play", "#059669", "#047857", self.toggle_animation)
        self.btn_all = Btn(controls, "Run All", "#2563eb", "#1d4ed8", self.run_all_matches)
        self.btn_reset = Btn(controls, "Reset", BORDER, "#4b5563", self.reset_tournament)
        for b in (self.btn_step, self.btn_play, self.btn_all, self.btn_reset):
            b.pack(side=tk.LEFT, padx=4)
        self.progress = ttk.Progressbar(self.root, style="Dark.Horizontal.TProgressbar",
                                        maximum=len(self.engine.match_pairs))
        self.progress.pack(fill=tk.X)
        self.info = tk.Label(self.root, text=HINT, bg=BG, fg=MUTED, font=(FONT, 9), anchor="w",
                             padx=24, pady=8)
        self.info.pack(side=tk.BOTTOM, fill=tk.X)
        main = tk.Frame(self.root, bg=BG, padx=16, pady=14)
        main.pack(fill=tk.BOTH, expand=True)
        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=2)
        main.rowconfigure(0, weight=1)
        self._build_matrix(main)
        self._build_leaderboard(main)

    def _build_matrix(self, parent):
        box = tk.LabelFrame(parent, text=" Head-to-Head Matrix ", bg=BG, fg=ACCENT,
                            font=(FONT, 11, "bold"), padx=10, pady=10, bd=1, relief="groove")
        box.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        grid = tk.Frame(box, bg=BG)
        grid.pack(fill=tk.BOTH, expand=True)
        tk.Label(grid, text="R \\ C", bg=CARD, fg=MUTED, font=(FONT, 8, "bold")).grid(
            row=0, column=0, padx=1, pady=1, sticky="nsew")
        for i, name in enumerate(self.names, start=1):
            lbl = tk.Label(grid, text=short(name, 8), bg=CARD, fg="#e5e7eb", font=(FONT, 8, "bold"), height=2)
            lbl.grid(row=0, column=i, padx=1, pady=1, sticky="nsew")
            self.col_hdr[name] = lbl
            grid.columnconfigure(i, weight=1, uniform="c", minsize=52)
        grid.columnconfigure(0, weight=0, minsize=96)
        grid.rowconfigure(0, weight=0)
        for ri, r in enumerate(self.names, start=1):
            grid.rowconfigure(ri, weight=1, uniform="r")
            hdr = tk.Label(grid, text=short(r, 13), bg=CARD, fg="#e5e7eb", font=(FONT, 8, "bold"),
                           anchor="w", padx=6)
            hdr.grid(row=ri, column=0, padx=1, pady=1, sticky="nsew")
            self.row_hdr[r] = hdr
            for ci, c in enumerate(self.names, start=1):
                cell = tk.Label(grid, text="—", bg=PANEL, fg="#4b5563", font=("Consolas", 8),
                                highlightthickness=1, highlightbackground=BG, cursor="hand2")
                cell.grid(row=ri, column=ci, padx=1, pady=1, sticky="nsew")
                if r == c:
                    cell.config(bg="#030712", fg="#1f2937", cursor="")
                    continue
                self.cells[(r, c)] = cell
                cell.bind("<Enter>", lambda e, r=r, c=c: self._hover(r, c, True))
                cell.bind("<Leave>", lambda e, r=r, c=c: self._hover(r, c, False))
                cell.bind("<Button-1>", lambda e, r=r, c=c: self.on_cell_click(r, c))

    def _build_leaderboard(self, parent):
        box = tk.LabelFrame(parent, text=" Leaderboard ", bg=BG, fg=ACCENT, font=(FONT, 11, "bold"),
                            padx=10, pady=10, bd=1, relief="groove")
        box.grid(row=0, column=1, sticky="nsew")
        cols = ("rank", "strategy", "avg", "w", "t", "l")
        self.tree = ttk.Treeview(box, columns=cols, show="headings", height=16, selectmode="none")
        for key, text, width, anchor in (
            ("rank", "#", 40, "center"), ("strategy", "Strategy", 170, "w"), ("avg", "Avg Pts", 80, "center"),
            ("w", "Wins", 50, "center"), ("t", "Ties", 50, "center"), ("l", "Losses", 55, "center"),
        ):
            self.tree.heading(key, text=text)
            self.tree.column(key, width=width, anchor=anchor, stretch=(key == "strategy"))
        self.tree.tag_configure("top1", foreground="#fcd34d")
        self.tree.tag_configure("top2", foreground="#e5e7eb")
        self.tree.tag_configure("top3", foreground="#fdba74")
        self.tree.tag_configure("flash", background="#1e3a8a")
        for n in self.names:
            self.tree.insert("", tk.END, iid=n, values=("", n, "0.00", 0, 0, 0))
        self.tree.pack(fill=tk.BOTH, expand=True)

    def _hover(self, r, c, on):
        self.cells[(r, c)].config(highlightbackground=ACCENT if on else BG)
        self.row_hdr[r].config(bg="#2563eb" if on else CARD)
        self.col_hdr[c].config(bg="#2563eb" if on else CARD)
        if not on:
            self.info.config(text=HINT)
            return
        d = self.engine.match_data.get((r, c))
        self.info.config(text=f"{r}  vs  {c}:   {d[0]} – {d[1]}   (click to replay)" if d
                         else f"{r}  vs  {c}:   not played yet")

    def _paint(self, a, b, sa, sb, animate):
        for r, c, x, y in ((a, b, sa, sb), (b, a, sb, sa)):
            cell = self.cells[(r, c)]
            if x > y:
                bg, fg = score_color(x, True), "#ffffff"
            elif x < y:
                bg, fg = score_color(y, False), "#ffffff"
            else:
                bg, fg = "#78350f", "#fde68a"
            cell.config(text=f"{x}–{y}", fg=fg)
            if animate:
                self.fades[(r, c)] = [AMBER, bg, 0]
                cell.config(bg=AMBER)
            else:
                self.fades.pop((r, c), None)
                cell.config(bg=bg)
        if self.fades and not self._fade_job:
            self._fade_tick()

    def _fade_tick(self):
        self._fade_job = None
        for key, f in list(self.fades.items()):
            f[2] += 1
            t = min(f[2] / FADE_STEPS, 1.0)
            self.cells[key].config(bg=blend(f[0], f[1], 1 - (1 - t) ** 2))
            if f[2] >= FADE_STEPS:
                del self.fades[key]
        if self.fades:
            self._fade_job = self.root.after(16, self._fade_tick)

    def _schedule_lb(self):
        if not self._lb_job:
            self._lb_job = self.root.after(80, self._refresh_leaderboard)

    def _refresh_leaderboard(self):
        self._lb_job = None
        for rank, (name, avg, w, t, l) in enumerate(self.engine.get_leaderboard(), start=1):
            self.tree.item(name, values=(rank, name, f"{avg:.2f}", w, t, l),
                           tags=(self.RANK_TAGS.get(rank, ""),))
            self.tree.move(name, "", rank - 1)
            if self.prev_rank.get(name, rank) != rank:
                self.tree.item(name, tags=("flash",))
                self.root.after(350, lambda n=name: self.tree.item(
                    n, tags=(self.RANK_TAGS.get(self.prev_rank.get(n), ""),)))
            self.prev_rank[name] = rank

    def _update_status(self):
        n, total = self.engine.current_idx, len(self.engine.match_pairs)
        self.progress["value"] = n
        if self.engine.done:
            top = self.engine.get_leaderboard()[0]
            self.status.config(text=f"✔ Complete  ·  🏆 {top[0]}  ({top[1]:.1f} avg pts)", fg="#fcd34d")
        else:
            self.status.config(text=f"Matches: {n} / {total}", fg=MUTED)
        state = "disabled" if (self.engine.done or self.busy) else "normal"
        for b in (self.btn_step, self.btn_play, self.btn_all):
            b.config(state=state)
        self._schedule_lb()

    def _delay(self):
        return int(900 / (self.speed.get() ** 1.6)) + 10

    def _play_one(self, animate=True):
        result = self.engine.step()
        if result:
            s1, s2, p1, p2 = result
            self._paint(s1.__name__, s2.__name__, p1, p2, animate)
        return result

    def step_once(self):
        if self.busy or self.animating or self.engine.done:
            return
        self._play_one()
        self._update_status()

    def toggle_animation(self):
        if self.busy or self.engine.done:
            return
        if self.animating:
            self._stop_animation()
        else:
            self.animating = True
            self.btn_play.restyle("⏸ Pause", "#dc2626", "#b91c1c")
            self._anim_tick()

    def _stop_animation(self):
        self.animating = False
        if self._job:
            self.root.after_cancel(self._job)
            self._job = None
        self.btn_play.restyle("▶ Play", "#059669", "#047857")

    def _anim_tick(self):
        self._job = None
        if not self.animating:
            return
        self._play_one()
        self._update_status()
        if self.engine.done:
            self._stop_animation()
            self.btn_play.config(state="disabled")
        else:
            self._job = self.root.after(self._delay(), self._anim_tick)

    def run_all_matches(self):
        if self.busy or self.engine.done:
            return
        self._stop_animation()
        self.busy = True
        self._batch()

    def _batch(self):
        t0 = time.perf_counter()
        while not self.engine.done and time.perf_counter() - t0 < 0.03:
            self._play_one(animate=False)
        if self.engine.done:
            self.busy = False
        else:
            self._job = self.root.after(1, self._batch)
        self._update_status()

    def reset_tournament(self):
        self._stop_animation()
        if self._job:
            self.root.after_cancel(self._job)
        self._job = None
        self.busy = False
        self.fades.clear()
        self.prev_rank.clear()
        self.engine = TournamentEngine(STRATEGIES)
        for (r, c), cell in self.cells.items():
            cell.config(text="—", bg=PANEL, fg="#4b5563")
        self.btn_play.config(state="normal")
        self._update_status()
        self._refresh_leaderboard()

    def on_cell_click(self, r, c):
        data = self.engine.match_data.get((r, c))
        if not data:
            self.info.config(text=f"{r}  vs  {c}:   not played yet")
            return
        MatchDetailWindow(self.root, r, c, data[0], data[1], data[2])

if __name__ == "__main__":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    TournamentUI(root)
    root.mainloop()