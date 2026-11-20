def pavlov(moves: list, strat_idx: int) -> int:
    if not moves:
        return COOPERATE
    opp_moves = [move[1 - strat_idx] for move in moves]
    pavlov_moves = [move[strat_idx] for move in moves]
    if opp_moves[-1] == COOPERATE and pavlov_moves[-1] == COOPERATE:
        return COOPERATE
    elif opp_moves[-1] == DEFECT and pavlov_moves[-1] == COOPERATE:
        return DEFECT
    elif opp_moves[-1] == COOPERATE and pavlov_moves[-1] == DEFECT:
        return DEFECT
    else:
        return COOPERATE
