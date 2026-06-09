from go_ravln.frontier.frontier_dataclass import Frontier
from go_ravln.wtrp.solver import WTRPSolver


def test_wtrp_solver_beats_nearest_greedy_when_semantic_weight_matters() -> None:
    frontiers = [
        Frontier("near_low_value", (0.0, 5.0), semantic_weight=1.0),
        Frontier("side_high_value", (5.0, 0.0), semantic_weight=100.0),
    ]
    solver = WTRPSolver()
    wtrp = solver.solve(frontiers, start_position=(0.0, 0.0))
    nearest = solver.solve_nearest_greedy(frontiers, start_position=(0.0, 0.0))

    assert wtrp.sequence[0].id == "side_high_value"
    assert wtrp.objective < nearest.objective
    assert wtrp.method == "exact_bruteforce"

