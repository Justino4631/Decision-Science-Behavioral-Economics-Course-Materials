def skyler(moves: list, strat_idx: int) -> int:
	if len(moves) < 2:
		return COOPERATE
	opp_idx = 1 - strat_idx
	if moves[-1][opp_idx] == DEFECT or (moves[-2][opp_idx] == DEFECT and moves[-1][strat_idx] == DEFECT):
		return DEFECT
	return COOPERATE
