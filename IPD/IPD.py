import os
import re
import json
import random
import inspect
from itertools import combinations_with_replacement
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext

# ======================================================================
# 1. GAME LOGIC & STRATEGIES
# ======================================================================

COOPERATE, DEFECT = 0, 1

# --- Built-in Strategies ---
def tft(moves: list, strat_idx: int) -> int:
    if not moves:
        return COOPERATE
    opp_idx = 1 - strat_idx
    return moves[-1][opp_idx]

def generous_tft(moves: list, strat_idx: int) -> int:
    if not moves:
        return COOPERATE
    opp_idx = 1 - strat_idx
    if moves[-1][opp_idx] == DEFECT:
        return COOPERATE if random.random() < 0.15 else DEFECT
    return COOPERATE

def tftt(moves: list, strat_idx: int) -> int:
    if not moves or len(moves) < 2:
        return COOPERATE
    opp_idx = 1 - strat_idx
    if moves[-1][opp_idx] == DEFECT and moves[-2][opp_idx] == DEFECT:
        return DEFECT
    return COOPERATE

def hard_tft(moves: list, strat_idx: int) -> int:
    if not moves or len(moves) < 2:
        return COOPERATE
    opp_idx = 1 - strat_idx
    if moves[-1][opp_idx] == DEFECT or moves[-2][opp_idx] == DEFECT:
        return DEFECT
    return COOPERATE

def random_tft(moves: list, strat_idx: int) -> int:
    if not moves:
        return COOPERATE
    opp_idx = 1 - strat_idx
    if random.random() < 0.05:
        return random.choice([COOPERATE, DEFECT])
    return moves[-1][opp_idx]

def friedman(moves: list, strat_idx: int) -> int:
    opp_idx = 1 - strat_idx
    opp_moves = [m[opp_idx] for m in moves]
    return DEFECT if DEFECT in opp_moves else COOPERATE

def graaskamp(moves: list, strat_idx: int) -> int:
    round_num = len(moves)
    opp_idx = 1 - strat_idx
    if round_num == 0:
        return COOPERATE
    def tit_for_tat():
        return moves[-1][opp_idx]
    if round_num < 50:
        return tit_for_tat()
    if round_num == 50:
        return DEFECT
    if round_num < 56:
        return tit_for_tat()
    opp_history = [m[opp_idx] for m in moves]
    my_history = [m[strat_idx] for m in moves]
    count_c = opp_history.count(COOPERATE)
    count_d = opp_history.count(DEFECT)
    total_moves = len(opp_history)
    expected = total_moves / 2.0
    chi_square = ((count_c - expected) ** 2 / expected) + ((count_d - expected) ** 2 / expected)
    if chi_square < 3.841:
        return DEFECT
    tft_matches = sum(1 for i in range(1, total_moves) if opp_history[i] == my_history[i - 1])
    if (tft_matches / (total_moves - 1)) >= 0.85:
        return tit_for_tat()
    if round_num % 8 == 0:
        return DEFECT
    return tit_for_tat()

def go_by_majority(moves: list, strat_idx: int) -> int:
    opp_idx = 1 - strat_idx
    opp_moves = [move[opp_idx] for move in moves]
    return COOPERATE if opp_moves.count(COOPERATE) >= opp_moves.count(DEFECT) else DEFECT

def tideman_and_chieruzzi(moves: list, strat_idx: int) -> int:
    opp_idx = 1 - strat_idx
    round_num = len(moves)
    if round_num == 0:
        return COOPERATE
    opp_history = [m[opp_idx] for m in moves]
    my_history = [m[strat_idx] for m in moves]
    opp_defects = opp_history.count(DEFECT)
    opp_coops = opp_history.count(COOPERATE)
    if round_num >= 20 and (opp_defects / round_num) > 0.60:
        return DEFECT
    expected = round_num / 2.0
    chi_square = ((opp_coops - expected) ** 2 / expected) + ((opp_defects - expected) ** 2 / expected)
    if moves[-1][opp_idx] == DEFECT:
        return DEFECT
    if chi_square > 3.841 and opp_defects > opp_coops:
        if round_num >= 4:
            recent_my_moves = my_history[-4:]
            if recent_my_moves != [DEFECT, DEFECT, COOPERATE, COOPERATE]:
                if my_history[-1] == DEFECT and my_history[-2] != DEFECT:
                    return DEFECT
                return COOPERATE
    return moves[-1][opp_idx]

def pavlov(moves: list, strat_idx: int) -> int:
    if not moves:
        return COOPERATE
    opp_idx = 1 - strat_idx
    opp_moves = [move[opp_idx] for move in moves]
    pavlov_moves = [move[strat_idx] for move in moves]
    if opp_moves[-1] == COOPERATE and pavlov_moves[-1] == COOPERATE:
        return COOPERATE
    elif opp_moves[-1] == DEFECT and pavlov_moves[-1] == COOPERATE:
        return DEFECT
    elif opp_moves[-1] == COOPERATE and pavlov_moves[-1] == DEFECT:
        return DEFECT
    else:
        return COOPERATE

def joss(moves: list, strat_idx: int) -> int:
    if not moves:
        return COOPERATE
    opp_idx = 1 - strat_idx
    if moves[-1][opp_idx] == COOPERATE:
        return DEFECT if random.random() < 0.1 else COOPERATE
    return DEFECT

def gradual(moves: list, strat_idx: int) -> int:
    if not moves:
        return COOPERATE
    opp_idx = 1 - strat_idx
    opp_history = [m[opp_idx] for m in moves]
    my_history = [m[strat_idx] for m in moves]
    opp_defects = opp_history.count(DEFECT)
    if opp_defects == 0:
        return COOPERATE
    required_defects = (opp_defects * (opp_defects + 1)) // 2
    my_defects = my_history.count(DEFECT)
    if my_defects < required_defects:
        return DEFECT
    if my_history[-1] == DEFECT:
        return COOPERATE
    if len(my_history) >= 2 and my_history[-2] == DEFECT and my_history[-1] == COOPERATE:
        return COOPERATE
    return COOPERATE

def prober(moves: list, strat_idx: int) -> int:
    round_num = len(moves)
    opp_idx = 1 - strat_idx
    if round_num == 0:
        return COOPERATE
    if round_num in (1, 2):
        return DEFECT
    opp_retaliated = (moves[1][opp_idx] == DEFECT) or (moves[2][opp_idx] == DEFECT)
    return moves[-1][opp_idx] if opp_retaliated else DEFECT

def tester(moves: list, strat_idx: int) -> int:
    round_num = len(moves)
    opp_idx = 1 - strat_idx
    if round_num == 0:
        return DEFECT
    if round_num == 1:
        return COOPERATE
    opp_retaliated = (moves[0][opp_idx] == DEFECT) or (moves[1][opp_idx] == DEFECT)
    if opp_retaliated:
        return moves[-1][opp_idx]
    else:
        return COOPERATE if round_num % 2 == 0 else DEFECT

def remorseful_prober(moves: list, strat_idx: int) -> int:
    round_num = len(moves)
    opp_idx = 1 - strat_idx
    if round_num == 0:
        return COOPERATE
    my_history = [m[strat_idx] for m in moves]
    opp_history = [m[opp_idx] for m in moves]
    if round_num >= 2:
        we_probed_2_turns_ago = (my_history[-2] == DEFECT and (round_num == 2 or opp_history[-3] == COOPERATE))
        opp_retaliated_last_turn = (opp_history[-1] == DEFECT)
        if we_probed_2_turns_ago and opp_retaliated_last_turn:
            return COOPERATE
    tft_move = opp_history[-1]
    if tft_move == COOPERATE and random.random() < 0.05:
        return DEFECT
    return tft_move

def adaptive(moves: list, strat_idx: int) -> int:
    if len(moves) < 3: return COOPERATE
    if len(moves) < 6: return DEFECT
    payoffs = {(0, 0): 3, (0, 1): 0, (1, 0): 5, (1, 1): 1}
    scores = {0: [0, 0], 1: [0, 0]}
    for m in moves:
        scores[m[strat_idx]][0] += payoffs[(m[strat_idx], m[1 - strat_idx])]
        scores[m[strat_idx]][1] += 1
    avg_c = scores[0][0] / scores[0][1] if scores[0][1] else 0
    avg_d = scores[1][0] / scores[1][1] if scores[1][1] else 0
    return COOPERATE if avg_c > avg_d else (DEFECT if avg_d > avg_c else moves[-1][strat_idx])

def downing(moves: list, strat_idx: int) -> int:
    if len(moves) < 2:
        return DEFECT
    opp_idx = 1 - strat_idx
    c_after_c, total_c = 0, 0
    c_after_d, total_d = 0, 0
    for i in range(1, len(moves)):
        prev_my, curr_opp = moves[i - 1][strat_idx], moves[i][opp_idx]
        if prev_my == COOPERATE:
            total_c += 1
            if curr_opp == COOPERATE: c_after_c += 1
        else:
            total_d += 1
            if curr_opp == COOPERATE: c_after_d += 1
    alpha = (c_after_c / total_c) if total_c else 0.5
    beta = (c_after_d / total_d) if total_d else 0.5
    ev_c = alpha * 3 + (1 - alpha) * 0
    ev_d = beta * 5 + (1 - beta) * 1
    return COOPERATE if ev_c >= ev_d else DEFECT

def grofman(moves: list, strat_idx: int) -> int:
    if len(moves) < 2:
        return COOPERATE
    opp_idx = 1 - strat_idx
    if moves[-1][strat_idx] == moves[-1][opp_idx]:
        return COOPERATE
    return COOPERATE if random.random() < (2 / 7) else DEFECT

def feld(moves: list, strat_idx: int) -> int:
    if not moves:
        return COOPERATE
    opp_idx = 1 - strat_idx
    if moves[-1][opp_idx] == DEFECT:
        return DEFECT
    prob_coop = max(0.0, 1.0 - (len(moves) / 200.0))
    return COOPERATE if random.random() < prob_coop else DEFECT

def always_c(moves: list, strat_idx: int) -> int:
    return COOPERATE

def always_d(moves: list, strat_idx: int) -> int:
    return DEFECT

def random_strat(moves: list, strat_idx: int) -> int:
    return random.choice([COOPERATE, DEFECT])

BUILTIN_STRATEGIES = [
    tft, generous_tft, tftt, hard_tft, random_tft, friedman, graaskamp,
    go_by_majority, tideman_and_chieruzzi, pavlov, joss, gradual,
    prober, tester, remorseful_prober, adaptive, downing, grofman,
    feld, always_c, always_d, random_strat
]

STRATEGY_DESCRIPTIONS = {
    'tft': 'Classic tit-for-tat strategy.',
    'generous_tft': 'Classic tit-for-tat with 15% to cooperate even when opponent defected.',
    'tftt': 'Classic tit-for-two-tats strategy.',
    'hard_tft': 'Tit-for-tat that defects if opponent defected in either of last two moves.',
    'random_tft': 'Tit-for-tat with a 5% chance to make a random move.',
    'friedman': 'Cooperate until opponent defects, then defect unconditionally.',
    'graaskamp': 'Play tit-for-tat until move 50, defect, then adapt based on opponent type.',
    'go_by_majority': 'Cooperate if opponent has cooperated more times than defected.',
    'tideman_and_chieruzzi': 'Defect if opponent defects > 60% of time, else use probability.',
    'pavlov': 'Classic Win-Stay Lose-Shift strategy (Pavlov).',
    'joss': 'Play tit-for-tat with 10% chance to defect.',
    'gradual': 'Play consecutive defects equal to total opponent defects upon retaliation.',
    'prober': 'Start C, D, D. If opponent retaliated, play TFT, else defect.',
    'tester': 'Start D, C. If opponent retaliated, play TFT, else alternate.',
    'remorseful_prober': 'Play TFT with 5% random defects, apologizes if retaliated.',
    'adaptive': 'Start CCC, DDD, then play best performing move.',
    'downing': 'Cooperates if opponent responds positively to cooperation.',
    'grofman': 'Cooperate twice, then mirror or cooperate with fixed probability.',
    'feld': 'Cooperates with variable probability based on round count.',
    'always_c': 'Always cooperate.',
    'always_d': 'Always defect.',
    'random_strat': 'Play a random move.'
}

# --- Game Engine ---
class Game:
    def __init__(self, strategies: list = [], num_rounds: int = 200) -> None:
        self.strategies = strategies
        self.num_rounds = 200  # Fixed sample size of 200 rounds
        self.results = {}

    def play_round(self, strategy1, strategy2) -> list:
        moves = []
        for i in range(self.num_rounds):
            s1_move = strategy1(moves, 0)
            s2_move = strategy2(moves, 1)
            actual1 = 1 - s1_move if random.random() < 0.05 else s1_move
            actual2 = 1 - s2_move if random.random() < 0.05 else s2_move
            moves.append((actual1, actual2))
        return moves

    def round_robin(self) -> dict:
        games_map = {}
        for s1, s2 in combinations_with_replacement(self.strategies, 2):
            moves = self.play_round(s1, s2)
            payouts = self._evaluate_round(moves)
            games_map[(s1, s2)] = (moves, payouts)
        self.results = games_map
        return games_map

    def _evaluate_round(self, moves) -> tuple:
        p1_tot, p2_tot = 0, 0
        for m1, m2 in moves:
            if m1 == 0 and m2 == 0:
                p1_tot += 3; p2_tot += 3
            elif m1 == 1 and m2 == 0:
                p1_tot += 5
            elif m1 == 0 and m2 == 1:
                p2_tot += 5
            else:
                p1_tot += 1; p2_tot += 1
        return (p1_tot, p2_tot)

    def rank_strategies(self) -> dict:
        if not self.results:
            self.round_robin()
        stats = {s.__name__: {"totals": 0, "matches": 0, "wins": 0, "ties": 0, "losses": 0} for s in self.strategies}
        for (s1, s2), (_, (p1, p2)) in self.results.items():
            n1, n2 = s1.__name__, s2.__name__
            stats[n1]["totals"] += p1; stats[n2]["totals"] += p2
            stats[n1]["matches"] += 1; stats[n2]["matches"] += 1
            if p1 > p2:
                stats[n1]["wins"] += 1; stats[n2]["losses"] += 1
            elif p2 > p1:
                stats[n2]["wins"] += 1; stats[n1]["losses"] += 1
            else:
                stats[n1]["ties"] += 1; stats[n2]["ties"] += 1
        summary = {
            s: {
                "avg_payout": data["totals"] / data["matches"],
                "wins": data["wins"], "ties": data["ties"], "losses": data["losses"]
            }
            for s, data in stats.items()
        }
        return dict(sorted(summary.items(), key=lambda x: x[1]["avg_payout"], reverse=True))

# --- Strategy Store (Persistence) ---
CUSTOM_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_strategies")
_SAFE_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

def strategy_template(func_name: str = "my_strategy") -> str:
    return (
        f'def {func_name}(moves: list, strat_idx: int) -> int:\n'
        f'    """Write your own strategy.\n'
        f'    Return 0 for COOPERATE or 1 for DEFECT.\n'
        f'    """\n'
        f'    if not moves:\n'
        f'        return COOPERATE\n\n'
        f'    opp_idx = 1 - strat_idx\n'
        f'    return moves[-1][opp_idx]\n'
    )

def compile_strategy(code_str: str, func_name: str):
    func_name = (func_name or "").strip()
    if not func_name:
        raise ValueError("Please provide a function name.")
    if not _SAFE_NAME_RE.match(func_name):
        raise ValueError(f"'{func_name}' is not a valid function name.")
    env = {"COOPERATE": 0, "DEFECT": 1, "random": random, "math": __import__("math")}
    try:
        exec(code_str, env)
    except Exception as e:
        raise ValueError(f"Code failed to compile:\n\n{e}")
    if func_name not in env or not callable(env[func_name]):
        raise ValueError(f"Function '{func_name}' was not defined in the code.")
    func = env[func_name]
    try:
        test_res = func([(0, 0), (1, 0)], 0)
    except Exception as e:
        raise ValueError(f"Error while test-running strategy:\n\n{e}")
    if test_res not in (0, 1):
        raise ValueError("Strategy must return 0 (COOPERATE) or 1 (DEFECT).")
    try:
        func.__source__ = code_str
    except Exception:
        pass
    return func

def ensure_custom_dir():
    os.makedirs(CUSTOM_DIR, exist_ok=True)

def save_strategy(func_name: str, code_str: str) -> str:
    compile_strategy(code_str, func_name)
    ensure_custom_dir()
    path = os.path.join(CUSTOM_DIR, f"{func_name}.py")
    with open(path, "w", encoding="utf-8") as f:
        f.write(code_str if code_str.endswith("\n") else code_str + "\n")
    return path

def load_custom_strategies() -> dict:
    ensure_custom_dir()
    found = {}
    if not os.path.exists(CUSTOM_DIR):
        return found
    for fname in os.listdir(CUSTOM_DIR):
        if not fname.endswith(".py"):
            continue
        name = fname[:-3]
        path = os.path.join(CUSTOM_DIR, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                code_str = f.read()
            func = compile_strategy(code_str, name)
            found[name] = func
        except Exception:
            continue
    return found

def all_strategies() -> dict:
    catalog = {s.__name__: s for s in BUILTIN_STRATEGIES}
    catalog.update(load_custom_strategies())
    return catalog


# ======================================================================
# 2. TKINTER UI APP
# ======================================================================

class IPDApp:
    def __init__(self, root):
        self.root = root
        self.root.title("IPD Arena — Iterated Prisoner's Dilemma Lab")
        self.root.geometry("1150x720")
        self.root.minsize(950, 620)

        self.strat_catalog = all_strategies()
        self.last_tournament_results = None

        self.bg_color = "#0f172a"
        self.panel_color = "#1e293b"
        self.card_color = "#334155"
        self.accent_color = "#38bdf8"
        self.text_color = "#f8fafc"
        self.text_dim = "#94a3b8"

        self.root.configure(bg=self.bg_color)
        self._setup_styles()

        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        sidebar = tk.Frame(main_frame, bg=self.panel_color, width=200)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        title_lbl = tk.Label(sidebar, text="⚡ IPD ARENA", bg=self.panel_color, fg=self.accent_color, font=("Segoe UI", 13, "bold"))
        title_lbl.pack(anchor="w", padx=20, pady=(25, 15))

        btn_arena = tk.Button(sidebar, text="⚔️  Match Arena", bg=self.card_color, fg=self.text_color, activebackground=self.accent_color, activeforeground=self.bg_color, bd=0, font=("Segoe UI", 10, "bold"), padx=10, pady=8, anchor="w", command=lambda: self.show_page("arena"))
        btn_arena.pack(fill=tk.X, padx=12, pady=4)

        btn_tourn = tk.Button(sidebar, text="🏆  Tournament", bg=self.card_color, fg=self.text_color, activebackground=self.accent_color, activeforeground=self.bg_color, bd=0, font=("Segoe UI", 10, "bold"), padx=10, pady=8, anchor="w", command=lambda: self.show_page("tournament"))
        btn_tourn.pack(fill=tk.X, padx=12, pady=4)

        self.cat_count_lbl = tk.Label(sidebar, text=f"{len(self.strat_catalog)} loaded", bg=self.panel_color, fg=self.text_dim, font=("Segoe UI", 9))
        self.cat_count_lbl.pack(side=tk.BOTTOM, anchor="w", padx=20, pady=20)

        self.content_frame = ttk.Frame(main_frame)
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.pages = {}
        self.pages["arena"] = self.build_arena_page(self.content_frame)
        self.pages["tournament"] = self.build_tournament_page(self.content_frame)

        self.show_page("arena")

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=self.bg_color)
        style.configure("TLabel", background=self.bg_color, foreground=self.text_color, font=("Segoe UI", 10))

    def show_page(self, name):
        for page in self.pages.values():
            page.pack_forget()
        self.pages[name].pack(fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------------
    # ARENA PAGE
    # ------------------------------------------------------------------
    def build_arena_page(self, parent):
        page = ttk.Frame(parent)
        
        header_frame = ttk.Frame(page)
        header_frame.pack(fill=tk.X, padx=25, pady=20)
        lbl_title = tk.Label(header_frame, text="Match Arena", bg=self.bg_color, fg=self.text_color, font=("Segoe UI", 16, "bold"))
        lbl_title.pack(anchor="w")
        lbl_sub = tk.Label(header_frame, text="Fixed sample size of 200 rounds per simulation.", bg=self.bg_color, fg=self.text_dim, font=("Segoe UI", 10))
        lbl_sub.pack(anchor="w", pady=(2, 0))

        ctrl = ttk.Frame(page)
        ctrl.pack(fill=tk.X, padx=25, pady=5)

        ttk.Label(ctrl, text="Animation Speed (ms):").pack(side=tk.LEFT, padx=(0, 8))
        self.speed_scale = ttk.Scale(ctrl, from_=10, to=300, value=40, orient=tk.HORIZONTAL, length=140)
        self.speed_scale.pack(side=tk.LEFT, padx=(0, 20))

        launch_btn = tk.Button(ctrl, text="▶ Launch Match (200 Rounds)", bg=self.accent_color, fg=self.bg_color, font=("Segoe UI", 10, "bold"), bd=0, padx=12, pady=6, cursor="hand2", command=self.launch_match)
        launch_btn.pack(side=tk.LEFT, padx=10)

        editors_frame = ttk.Frame(page)
        editors_frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=15)

        self.p1_editor = self.build_player_editor(editors_frame, "PLAYER 1")
        self.p1_editor["frame"].pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.p2_editor = self.build_player_editor(editors_frame, "PLAYER 2")
        self.p2_editor["frame"].pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        self.refresh_strategy_combos()
        return page

    def build_player_editor(self, parent, title):
        frame = tk.LabelFrame(parent, text=f" {title} ", bg=self.panel_color, fg=self.accent_color, font=("Segoe UI", 11, "bold"), bd=1, relief=tk.SOLID, padx=12, pady=12)
        
        top_row = tk.Frame(frame, bg=self.panel_color)
        top_row.pack(fill=tk.X, pady=(0, 8))

        combo = ttk.Combobox(top_row, state="readonly", width=22)
        combo.pack(side=tk.LEFT)
        
        name_entry = tk.Entry(top_row, width=16, bg=self.card_color, fg=self.text_color, insertbackground="white", bd=1, relief=tk.SOLID, font=("Segoe UI", 10))
        name_entry.pack(side=tk.RIGHT)
        tk.Label(top_row, text="Name:", bg=self.panel_color, fg=self.text_dim, font=("Segoe UI", 9, "bold")).pack(side=tk.RIGHT, padx=6)

        desc_lbl = tk.Label(frame, text="", bg=self.panel_color, fg=self.text_dim, font=("Segoe UI", 9), wraplength=420, justify=tk.LEFT)
        desc_lbl.pack(anchor="w", pady=(0, 8))

        code_box = scrolledtext.ScrolledText(frame, wrap=tk.NONE, height=14, bg="#0b0f19", fg=self.text_color, insertbackground="white", font=("Consolas", 10), bd=1, relief=tk.SOLID)
        code_box.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        save_btn = tk.Button(frame, text="💾 Save Strategy", bg=self.card_color, fg=self.text_color, activebackground=self.accent_color, activeforeground=self.bg_color, font=("Segoe UI", 9, "bold"), bd=0, padx=10, pady=6, cursor="hand2")
        save_btn.pack(anchor="w")

        editor_obj = {
            "frame": frame,
            "combo": combo,
            "name_entry": name_entry,
            "desc_lbl": desc_lbl,
            "code_box": code_box,
            "save_btn": save_btn
        }

        combo.bind("<<ComboboxSelected>>", lambda e, ed=editor_obj: self.on_strategy_selected(ed))
        save_btn.config(command=lambda ed=editor_obj: self.save_player_strategy(ed))

        return editor_obj

    def refresh_strategy_combos(self):
        self.strat_catalog = all_strategies()
        names = ["➕ New strategy..."] + sorted(self.strat_catalog.keys())
        for ed in [self.p1_editor, self.p2_editor]:
            ed["combo"]['values'] = names
            if not ed["combo"].get():
                ed["combo"].set(names[1] if len(names) > 1 else names[0])
                self.on_strategy_selected(ed)
        self.cat_count_lbl.config(text=f"{len(self.strat_catalog)} loaded")

    def on_strategy_selected(self, ed):
        choice = ed["combo"].get()
        if choice == "➕ New strategy...":
            ed["name_entry"].delete(0, tk.END)
            ed["name_entry"].insert(0, "custom_strat")
            ed["desc_lbl"].config(text="Write your own custom strategy.")
            ed["code_box"].delete("1.0", tk.END)
            ed["code_box"].insert("1.0", strategy_template("custom_strat"))
        else:
            func = self.strat_catalog.get(choice)
            if not func: return
            ed["name_entry"].delete(0, tk.END)
            ed["name_entry"].insert(0, choice)
            ed["desc_lbl"].config(text=STRATEGY_DESCRIPTIONS.get(func.__name__, "Custom user strategy."))
            try:
                src = getattr(func, "__source__", None) or inspect.getsource(func)
            except Exception:
                src = f"# Source code unavailable for {choice}"
            ed["code_box"].delete("1.0", tk.END)
            ed["code_box"].insert("1.0", src)

    def save_player_strategy(self, ed):
        name = ed["name_entry"].get().strip()
        code_str = ed["code_box"].get("1.0", tk.END)
        try:
            save_strategy(name, code_str)
            self.refresh_strategy_combos()
            ed["combo"].set(name)
            messagebox.showinfo("Success", f"Strategy '{name}' saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def launch_match(self):
        try:
            s1_name = self.p1_editor["name_entry"].get().strip()
            s1_code = self.p1_editor["code_box"].get("1.0", tk.END)
            s1_func = compile_strategy(s1_code, s1_name)

            s2_name = self.p2_editor["name_entry"].get().strip()
            s2_code = self.p2_editor["code_box"].get("1.0", tk.END)
            s2_func = compile_strategy(s2_code, s2_name)
        except Exception as e:
            messagebox.showerror("Compilation Error", str(e))
            return

        game = Game(strategies=[s1_func, s2_func], num_rounds=200)
        moves = game.play_round(s1_func, s2_func)

        MatchWindow(self.root, s1_name, s2_name, moves, int(self.speed_scale.get()))

    # ------------------------------------------------------------------
    # TOURNAMENT PAGE
    # ------------------------------------------------------------------
    def build_tournament_page(self, parent):
        page = ttk.Frame(parent)
        
        header_frame = ttk.Frame(page)
        header_frame.pack(fill=tk.X, padx=25, pady=20)
        lbl_title = tk.Label(header_frame, text="Round Robin Tournament", bg=self.bg_color, fg=self.text_color, font=("Segoe UI", 16, "bold"))
        lbl_title.pack(anchor="w")
        lbl_sub = tk.Label(header_frame, text="All strategies compete against each other across 200 rounds per match.", bg=self.bg_color, fg=self.text_dim, font=("Segoe UI", 10))
        lbl_sub.pack(anchor="w", pady=(2, 0))

        ctrl = ttk.Frame(page)
        ctrl.pack(fill=tk.X, padx=25, pady=5)

        run_btn = tk.Button(ctrl, text="🚀 Run Tournament (200 Rounds/Match)", bg=self.accent_color, fg=self.bg_color, font=("Segoe UI", 10, "bold"), bd=0, padx=12, pady=6, cursor="hand2", command=self.run_tournament)
        run_btn.pack(side=tk.LEFT, padx=(0, 10))

        export_btn = tk.Button(ctrl, text="💾 Export JSON", bg=self.card_color, fg=self.text_color, activebackground=self.accent_color, activeforeground=self.bg_color, font=("Segoe UI", 10, "bold"), bd=0, padx=12, pady=6, cursor="hand2", command=self.export_json)
        export_btn.pack(side=tk.LEFT)

        table_frame = tk.Frame(page, bg=self.panel_color)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=15)

        columns = ("rank", "strategy", "avg_payout", "wins", "ties", "losses")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=16)
        self.tree.heading("rank", text="Rank")
        self.tree.heading("strategy", text="Strategy Name")
        self.tree.heading("avg_payout", text="Avg Payout / Round")
        self.tree.heading("wins", text="Wins")
        self.tree.heading("ties", text="Ties")
        self.tree.heading("losses", text="Losses")
        
        self.tree.column("rank", width=60, anchor="center")
        self.tree.column("strategy", width=220)
        self.tree.column("avg_payout", width=130, anchor="center")
        self.tree.column("wins", width=80, anchor="center")
        self.tree.column("ties", width=80, anchor="center")
        self.tree.column("losses", width=80, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        return page

    def run_tournament(self):
        active_strats = list(self.strat_catalog.values())
        if not active_strats:
            messagebox.showwarning("Warning", "No strategies available.")
            return

        game = Game(strategies=active_strats, num_rounds=200)
        results = game.rank_strategies()
        self.last_tournament_results = results

        for row in self.tree.get_children():
            self.tree.delete(row)

        for rank, (strat_name, data) in enumerate(results.items(), start=1):
            self.tree.insert("", tk.END, values=(
                str(rank), strat_name, f"{data['avg_payout']:.3f}",
                str(data["wins"]), str(data["ties"]), str(data["losses"])
            ))
        messagebox.showinfo("Complete", "Tournament finished successfully!")

    def export_json(self):
        if not self.last_tournament_results:
            messagebox.showwarning("Warning", "Run tournament first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if path:
            with open(path, "w") as f:
                json.dump(self.last_tournament_results, f, indent=4)
            messagebox.showinfo("Exported", f"Successfully saved to {path}")


# ======================================================================
# 3. MATCH ANIMATION POPUP (Auto Full-Screen, Multi-Row Wrapping)
# ======================================================================
class MatchWindow(tk.Toplevel):
    PAYOFFS = {(0, 0): (3, 3), (1, 0): (5, 0), (0, 1): (0, 5), (1, 1): (1, 1)}

    def __init__(self, parent, p1_name, p2_name, moves, speed_ms):
        super().__init__(parent)
        self.title(f"Match Arena: {p1_name} vs {p2_name}")
        self.geometry("720x480")
        self.configure(bg="#0f172a")

        try:
            self.state('zoomed')
        except Exception:
            self.attributes('-zoomed', True)

        self.p1_name = p1_name
        self.p2_name = p2_name
        self.moves = moves
        self.speed_ms = speed_ms
        self.current_step = 0
        self.p1_score = 0
        self.p2_score = 0
        self.is_paused = False

        header = tk.Frame(self, bg="#0f172a")
        header.pack(fill=tk.X, padx=25, pady=15)
        title_lbl = tk.Label(header, text=f"⚔️ {p1_name}  vs  {p2_name}", bg="#0f172a", fg="#f8fafc", font=("Segoe UI", 13, "bold"))
        title_lbl.pack(side=tk.LEFT)

        score_frame = tk.Frame(self, bg="#1e293b", padx=20, pady=10)
        score_frame.pack(fill=tk.X, padx=25, pady=(0, 15))
        
        self.p1_score_lbl = tk.Label(score_frame, text=f"{p1_name}: 0", bg="#1e293b", fg="#38bdf8", font=("Segoe UI", 12, "bold"))
        self.p1_score_lbl.pack(side=tk.LEFT)
        self.p2_score_lbl = tk.Label(score_frame, text=f"{p2_name}: 0", bg="#1e293b", fg="#f43f5e", font=("Segoe UI", 12, "bold"))
        self.p2_score_lbl.pack(side=tk.RIGHT)

        # Canvas for multi-row wrapping display
        self.canvas = tk.Canvas(self, bg="#0b0f19", height=320, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=25, pady=10)

        ctrl = tk.Frame(self, bg="#0f172a")
        ctrl.pack(fill=tk.X, padx=25, pady=15)
        
        self.pause_btn = tk.Button(ctrl, text="⏸ Pause", bg="#334155", fg="#f8fafc", font=("Segoe UI", 10, "bold"), bd=0, padx=14, pady=8, cursor="hand2", command=self.toggle_pause)
        self.pause_btn.pack(side=tk.LEFT)

        self.after(self.speed_ms, self.tick)

    def toggle_pause(self):
        self.is_paused = not self.is_paused
        self.pause_btn.config(text="▶ Resume" if self.is_paused else "⏸ Pause")

    def tick(self):
        if self.is_paused:
            self.after(200, self.tick)
            return

        if self.current_step >= len(self.moves):
            return

        m1, m2 = self.moves[self.current_step]
        p1_pts, p2_pts = self.PAYOFFS[(m1, m2)]
        self.p1_score += p1_pts
        self.p2_score += p2_pts

        self.p1_score_lbl.config(text=f"{self.p1_name}: {self.p1_score}")
        self.p2_score_lbl.config(text=f"{self.p2_name}: {self.p2_score}")

        # Multi-row wrapping calculation (50 rounds per row, exactly 2 rows for 200 rounds)
        max_per_row = 60
        row = self.current_step // max_per_row
        col = self.current_step % max_per_row

        x = 40 + (col * 22)
        y_offset = row * 120

        c1 = "#10b981" if m1 == 0 else "#f43f5e"
        c2 = "#10b981" if m2 == 0 else "#f43f5e"
        
        self.canvas.create_rectangle(x, 30 + y_offset, x + 16, 65 + y_offset, fill=c1, outline="")
        self.canvas.create_rectangle(x, 75 + y_offset, x + 16, 110 + y_offset, fill=c2, outline="")

        self.current_step += 1
        if self.current_step < len(self.moves):
            self.after(self.speed_ms, self.tick)


def main():
    root = tk.Tk()
    app = IPDApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()