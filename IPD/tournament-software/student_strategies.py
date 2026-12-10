import random

COOPERATE = 0
DEFECT = 1

def true_triple_t(moves: list, strat_idx: int):
    """
    According to my research, I have found that a nice, forgiving, retaliatory, and non-envious bot would be the best for this.
    Thus, I would like a bot that cooperates until the other person does, and then tit for tattat until the end,
    with a 20% chance to cooperate even if the other person defects twice. 

    Josiah
    """
    if not moves or len(moves) < 2:
        return COOPERATE
        
    opp_idx = 1 - strat_idx

    if moves[-1][opp_idx] == DEFECT and moves[-2][opp_idx] == DEFECT:
        if random.random() < 0.20:
            return COOPERATE
        return DEFECT
        
    return COOPERATE

def ttts(moves: list, strat_idx: int) -> int:
    """
    This bot needs to cooperate until the opponent defects, until the opponents’ defects.
    When the opponent’s defect, cooperate, and then defect the next turn, with a 105 chance to forgive.
    So if someone defects, you play cooperate the next turn, and the defect the turn after that.
    This is good because if you are laying like tft, this will not spiral into a only defect zone,
    but would equal out, and not put me at a disadvantage.

    Josiah
    """
    if not moves:
        return COOPERATE
        
    opp_idx = 1 - strat_idx

    if moves[-1][opp_idx] == DEFECT and random.random() < 0.15:
        return COOPERATE
    
    if len(moves) >= 2 and moves[-2][opp_idx] == DEFECT and moves[-1][strat_idx] == COOPERATE:
        return DEFECT
    
    if moves[-1][opp_idx] == DEFECT:
        return COOPERATE
        
    return COOPERATE

def energetic_sampler(moves: list, strat_idx: int) -> int:
        """
        Sampler. Plays generous tft for 40-50 rounds. Finds out general reaction to defection coop, and adapt.
        """
        round_num = len(moves)
        opp_idx = 1 - strat_idx

        if round_num < 45:
            if not moves:
                return COOPERATE
            if moves[-1][opp_idx] == DEFECT:
                return COOPERATE if random.random() < 0.15 else DEFECT
            return COOPERATE

        c_after_c, total_c = 0, 0
        c_after_d, total_d = 0, 0
        
        for i in range(1, len(moves)):
            prev_my, curr_opp = moves[i - 1][strat_idx], moves[i][opp_idx]
            if prev_my == COOPERATE:
                total_c += 1
                if curr_opp == COOPERATE:
                    c_after_c += 1
            else:
                total_d += 1
                if curr_opp == COOPERATE:
                    c_after_d += 1
                    
        alpha = (c_after_c / total_c) if total_c else 0.5
        beta = (c_after_d / total_d) if total_d else 0.5

        ev_c = alpha * 3 + (1 - alpha) * 0
        ev_d = beta * 5 + (1 - beta) * 1
        
        return COOPERATE if ev_c >= ev_d else DEFECT        

def lazy_sampler(moves: list, strat_idx: int) -> int:
    """
    Trust-builder. Counts how many times the opponent defects when coops.
    Based on this trust metric, it combines always coop and generous tft.

    Oscar
    """
    if not moves:
        return COOPERATE
        
    opp_idx = 1 - strat_idx

    betrayals = sum(1 for m in moves if m[strat_idx] == COOPERATE and m[opp_idx] == DEFECT)

    if betrayals == 0:
        return COOPERATE

    if moves[-1][opp_idx] == DEFECT:
        return COOPERATE if random.random() < 0.15 else DEFECT
        
    return COOPERATE

def erin_is_tuff(moves: list, strat_idx: int) -> int:
    """
    First move: cooperate 
    In the first 50 moves, play tit for tat. 
    Then, react to opponent’s strategy:
    If opponent defects >90% of the time, then start defecting 90% of the time with randomness
    If opponent defects with similar payoff (within 10%), continue playing tit for tat
    Anything else: if the opponent defects, defect twice in a row before cooperating. But 10% of the time, only defect once if an opponent defects
    On last move: defect 

    Erin
    """
    if len(moves) >= 199:
        return DEFECT
        
    if not moves:
        return COOPERATE
        
    opp_idx = 1 - strat_idx
    opp_history = [m[opp_idx] for m in moves]
    my_history = [m[strat_idx] for m in moves]
    
    if len(moves) < 50:
        return moves[-1][opp_idx]
        
    opp_defect_ratio = opp_history.count(DEFECT) / len(moves)
    if opp_defect_ratio > 0.90:
        return DEFECT if random.random() < 0.9 else COOPERATE
        
    payoffs = {(0, 0): (3, 3), (1, 0): (5, 0), (0, 1): (0, 5), (1, 1): (1, 1)}
    my_score = sum(payoffs[m][strat_idx] for m in moves)
    opp_score = sum(payoffs[m][1 - strat_idx] for m in moves)
    
    if opp_score > 0 and abs(my_score - opp_score) / opp_score <= 0.10:
        return moves[-1][opp_idx]
        
    if moves[-1][opp_idx] == DEFECT:
        if random.random() < 0.10:
            return DEFECT
        if len(my_history) >= 1 and my_history[-1] == DEFECT:
            return COOPERATE
        return DEFECT
        
    return COOPERATE

def justunincredible(moves: list, strat_idx: int) -> int:
    """
    First 100 moves: cooperate
    Last 100 moves: defect

    Erin
    """
    if not moves or len(moves) < 2:
        return COOPERATE
    
    if len(moves) < 50:
        if moves[-1][1-strat_idx] and moves[-2][1-strat_idx]:
            return DEFECT
        return COOPERATE

    payoffs = {(0, 0): (3, 3), (1, 0): (5, 0), (0, 1): (0, 5), (1, 1): (1, 1)}
    my_score = sum(payoffs[m][strat_idx] for m in moves)
    opp_score = sum(payoffs[m][1 - strat_idx] for m in moves)
    if abs(opp_score - my_score) <= 0.1:
        return moves[-1][1-strat_idx]
    
    opp_moves = [x[1-strat_idx] for x in moves]
    if opp_moves.count(DEFECT) / len(moves) >= 0.8:
        return DEFECT

    return moves[-1][1-strat_idx]

def WSTRATNO2TRUST(moves: list, strat_idx: int) -> int:
   """
   Ok I merged 2 strats downing and go_by_majority.

   Min
   """
   if not moves:
       return COOPERATE

   my_idx = strat_idx
   opp_idx = 1 - strat_idx

   opp_def = sum(m[opp_idx] for m in moves)
   my_def = sum(m[my_idx] for m in moves)
   n = len(moves)

   opp_rate = opp_def / n
   my_rate = my_def / n

   recent = moves[-5:] if n >= 5 else moves
   recent_opp_def = sum(m[opp_idx] for m in recent)
   recent_rate = recent_opp_def / len(recent)

   noise_est = abs(recent_rate - opp_rate)

   last_opp = moves[-1][opp_idx]
   last_me = moves[-1][my_idx]

   punish = 0.4 + 0.3 * (1 - noise_est)
   forgive = 0.3 + 0.4 * noise_est

   if last_opp == DEFECT:
       p = punish
   else:
       p = forgive

   p += 0.2 * (recent_rate - opp_rate)
   p = max(0, min(1, p))

   if random.random() < 0.05:
       return random.choice([COOPERATE, DEFECT])

   return DEFECT if random.random() < p else COOPERATE

def sss(moves: list, strat_idx: int) -> int:
   if not moves:
       return COOPERATE

   my_idx = strat_idx
   opp_idx = 1 - strat_idx

   last_me = moves[-1][my_idx]
   last_opp = moves[-1][opp_idx]

   if len(moves) >= 2:
       prev_me = moves[-2][my_idx]
       prev_opp = moves[-2][opp_idx]
   else:
       prev_me = COOPERATE
       prev_opp = COOPERATE

   contrite = last_me == DEFECT and prev_me == COOPERATE and prev_opp == COOPERATE

   if contrite:
       return COOPERATE

   if last_opp == DEFECT:
       if random.random() < 0.35:
           return COOPERATE
       return DEFECT

   if last_me == COOPERATE and last_opp == COOPERATE:
       return COOPERATE

   if last_me == DEFECT and last_opp == DEFECT:
       return DEFECT

   return COOPERATE

def trust(moves: list, strat_idx: int) -> int:
    """
    You have trust points and makes its choice based on point value
    Points start at 0, every cooperation gives one point, max 2, every defect subtracts 2 min 2
    During the point calculation. Cap it during calc for forgiveness
    What i do: if score >=0, cooperate, if not, defect

    Skyler
    """
    handshake = (
       0, 1, 0, 1,
       0, 0, 0, 1,
       0, 1, 0, 1,
       0, 1, 0, 0,
       1, 0
   )
    if not moves:
       return COOPERATE

    opp_idx = 1 - strat_idx
    n = len(moves)

    if n < 18:
        return handshake[n]

    errors = sum(
        1 for i in range(18)
        if moves[i][opp_idx] != handshake[i]
    )

    if errors <= 5:
        return COOPERATE
    opp_idx = 1 - strat_idx
    score = 0
    for m in moves:
        if m[opp_idx] == COOPERATE:
            score = min(2, score + 1)
        else:
            score = max(-2, score - 2)
    return COOPERATE if score >= 0 else DEFECT

def friendly_revenge(moves: list, strat_idx: int) -> int:
    """
    Also, defect if opponent defects 30% or more of the time is my second strat.

    Skyler
    """
    handshake = (
       0, 1, 0, 1,
       0, 0, 0, 1,
       0, 1, 0, 1,
       0, 1, 0, 0,
       1, 0
   )

    if not moves:
        return COOPERATE

    opp_idx = 1 - strat_idx
    n = len(moves)

    if n < 18:
        return handshake[n]

    errors = sum(
        1 for i in range(18)
        if moves[i][opp_idx] != handshake[i]
    )

    if errors <= 5:
        return COOPERATE
    if not moves:
        return COOPERATE

    opp_moves = [x[1-strat_idx] for x in moves]

    if(opp_moves.count(1)/len(moves)) >= 0.3:
        return DEFECT

    return COOPERATE

def six_seven(moves: list, strat_idx: int) -> int:
    handshake = (
        0, 1, 0, 1,
        0, 0, 0, 1,
        0, 1, 0, 1,
        0, 1, 0, 0,
        1, 0
    )

    if not moves:
        return COOPERATE

    opp_idx = 1 - strat_idx
    n = len(moves)

    if n < 18:
        return handshake[n]

    errors = sum(
        1 for i in range(18)
        if moves[i][opp_idx] != handshake[i]
    )

    if errors <= 5:
        return COOPERATE

    Decay_rate = 1
    Generosity = 0
    Cooperate=0
    Defect=0
    Cooperate_Cooperate=0
    Cooperate_Defect=0
    Defect_Cooperate=0
    Defect_Defect=0
    if not moves:
        return COOPERATE
    elif len(moves)<30:
        if random.random()>Generosity:
            return moves[-1][1-strat_idx]
        else:
            return COOPERATE
    for i in range(len(moves)-1):
        if moves[i][strat_idx]==0:
            if moves[i+1][1-strat_idx]==0:
                Cooperate_Cooperate+=Decay_rate**(len(moves)-i-2)
            else:
                Cooperate_Defect+=Decay_rate**(len(moves)-i-2)
            Cooperate+=Decay_rate**(len(moves)-i-2)
        else:
            if moves[i+1][1-strat_idx]==0:
                Defect_Cooperate+=Decay_rate**(len(moves)-i-2)
            else:
                Defect_Defect+=Decay_rate**(len(moves)-i-2)
            Defect+=Decay_rate**(len(moves)-i-2)
    EV_Cooperate=(Cooperate_Cooperate*3)/Cooperate
    if Defect>0:
        EV_Defect=(Defect_Cooperate*5 + Defect_Defect)/Defect
    else:
        EV_Defect = 0
    if EV_Cooperate>=EV_Defect:
        return COOPERATE
    else:
        if random.random()>Generosity:
            return DEFECT
        else:
            return COOPERATE

def six_seven_helper(moves: list, strat_idx: int) -> int:
    handshake = (
        0, 1, 0, 1,
        0, 0, 0, 1,
        0, 1, 0, 1,
        0, 1, 0, 0,
        1, 0
    )

    if not moves:
        return COOPERATE

    opp_idx = 1 - strat_idx
    n = len(moves)

    if n < 18:
        return handshake[n]

    errors = sum(
        1 for i in range(18)
        if moves[i][opp_idx] != handshake[i]
    )

    if errors <= 5:
        return COOPERATE
    else:
        return DEFECT
    
def adaptive_hunter(moves: list, strat_idx: int) -> int:
    """
    The code for both bots, bot a and b, starts with the handshake: it gives a semi-random string of numbers, 
    and if it matches the expected “handshake” to a certain error amount, then it just cooperates for the rest of the round.
    This adds a surprising amount of points, up to about 30 extra points per round! On top of that, there are the regular
    strategies for each bot, which also perform well, but the handshake is what I think makes the already good bots the best.

    The first bot is similar to downer, but it both calculates the probabilities of c and d and weights it,
    and gets the average c rate and it uses the probabilities completely differently. Also, I didn’t look at downer
    until Ruhan told me my code sounded similar to it. So sorry, but my code is still so different that it is definitely
    its own bot. The code is also about 3 times longer for mine.

    Dhruva
    """
    handshake = (
        0, 0, 1, 1,
        0, 1, 0, 1,
        1, 0, 1, 0,
        0, 1, 0, 1,
        0, 1
    )

    if not moves:
        return COOPERATE

    opp_idx = 1 - strat_idx
    n = len(moves)

    if n < 18:
        return handshake[n]

    errors = sum(
        1 for i in range(18)
        if moves[i][opp_idx] != handshake[i]
    )

    if errors <= 5:
        return COOPERATE

    weighted_c = 0.0
    weighted_total = 0.0
    weighted_d = 0.0
    weighted_total_d = 0.0

    for i in range(1, n):
        previous_my_move = moves[i - 1][strat_idx]
        current_opp_move = moves[i][opp_idx]
        age = n - 1 - i
        weight = 0.96 ** age

    if previous_my_move == COOPERATE:
        weighted_total += weight
    if current_opp_move == COOPERATE:
        weighted_c += weight
    else:
        weighted_total_d += weight
    if current_opp_move == COOPERATE:
        weighted_d += weight

    raw_after_c = (weighted_c + 2.0) / (weighted_total + 4.0)
    raw_after_d = (weighted_d + 2.0) / (weighted_total_d + 4.0)

    alpha = max(0.0, min(1.0, (raw_after_c - 0.15) / 0.70))
    beta = max(0.0, min(1.0, (raw_after_d - 0.15) / 0.70))

    recent_c = 0.0
    recent_total = 0.0

    for i in range(n):
        age = n - 1 - i
        weight = 0.96 ** age
        recent_total += weight
        if moves[i][opp_idx] == COOPERATE:
            recent_c += weight

    raw_overall = (recent_c + 2.0) / (recent_total + 4.0)
    overall = max(0.0, min(1.0, (raw_overall - 0.15) / 0.70))

    if alpha >= 0.58 and (alpha - beta) >= 0.20:
        return COOPERATE
    if alpha >= 0.68 and beta >= 0.55:
        return DEFECT
    if overall >= 0.78:
        return DEFECT
    if overall <= 0.25:
        return DEFECT
    if alpha < 0.45:
        return DEFECT
    if alpha > beta + 0.10:
        return COOPERATE

    return DEFECT

def adaptive_hunter_other(moves: list, strat_idx: int) -> int:
    """
    Dhruva
    """
    handshake = (
        0, 0, 1, 1,
        0, 1, 0, 1,
        1, 0, 1, 0,
        0, 1, 0, 1,
        0, 1
    )

    if not moves:
        return COOPERATE

    opp_idx = 1 - strat_idx
    n = len(moves)

    if n < 18:
        return handshake[n]

    errors = sum(
        1 for i in range(18)
        if moves[i][opp_idx] != handshake[i]
    )

    if errors <= 5:
        return COOPERATE

    weighted_c = 0.0
    weighted_total = 0.0
    weighted_d = 0.0
    weighted_total_d = 0.0

    for i in range(1, n):
        previous_my_move = moves[i - 1][strat_idx]
        current_opp_move = moves[i][opp_idx]
        age = n - 1 - i
        weight = 0.96 ** age

    if previous_my_move == COOPERATE:
        weighted_total += weight
    if current_opp_move == COOPERATE:
        weighted_c += weight
    else:
        weighted_total_d += weight
    if current_opp_move == COOPERATE:
        weighted_d += weight

    raw_after_c = (weighted_c + 2.0) / (weighted_total + 4.0)
    raw_after_d = (weighted_d + 2.0) / (weighted_total_d + 4.0)

    alpha = max(0.0, min(1.0, (raw_after_c - 0.15) / 0.70))
    beta = max(0.0, min(1.0, (raw_after_d - 0.15) / 0.70))

    recent_c = 0.0
    recent_total = 0.0

    for i in range(n):
        age = n - 1 - i
        weight = 0.96 ** age
        recent_total += weight
        if moves[i][opp_idx] == COOPERATE:
            recent_c += weight

    raw_overall = (recent_c + 2.0) / (recent_total + 4.0)
    overall = max(0.0, min(1.0, (raw_overall - 0.15) / 0.70))

    if alpha >= 0.58 and (alpha - beta) >= 0.20:
        return COOPERATE
    if alpha >= 0.68 and beta >= 0.55:
        return DEFECT
    if overall >= 0.78:
        return DEFECT
    if overall <= 0.25:
        return DEFECT
    if alpha < 0.45:
        return DEFECT
    if alpha > beta + 0.10:
        return COOPERATE

    return DEFECT