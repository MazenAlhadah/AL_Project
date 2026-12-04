"""
cultural_solver.py
Cultural Algorithm Solver (Population Space + Situational & Normative Belief Space)
for 4x4, 6x6, and 9x9 Sudoku puzzles.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np

import os
import sys

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from sudoku_utils import get_box_dims


@dataclass
class CulturalResult:
    solved: bool
    solution: List[List[int]]
    generations: int
    evaluations: int
    final_conflicts: int
    elapsed_ms: float
    best_fitness_history: List[int] = field(default_factory=list)
    avg_fitness_history: List[float] = field(default_factory=list)
    trace_snapshots: List[Tuple[int, int, List[List[int]]]] = field(default_factory=list)


class BeliefSpace:
    """
    Dual-inheritance Belief Space storing:
      - Situational Knowledge: top-k exemplar solutions seen across generations.
      - Normative Knowledge: cell-level digit confidence matrix P[r][c][v]
        updated from accepted high-fitness individuals.
    """

    def __init__(self, n: int, fixed_mask: List[List[bool]], top_k: int = 5, learning_rate: float = 0.35):
        self.n = n
        self.fixed_mask = fixed_mask
        self.top_k = top_k
        self.learning_rate = learning_rate
        self.situational: List[Tuple[int, List[List[int]]]] = []
        self.normative: np.ndarray = np.ones((n, n, n), dtype=np.float64) / n

    def update(self, accepted: List[Tuple[int, List[List[int]]]]) -> None:
        if not accepted:
            return

        # 1. Update Situational Knowledge
        combined = self.situational + [(fit, [row[:] for row in ind]) for fit, ind in accepted]
        combined.sort(key=lambda item: item[0])
        self.situational = combined[: self.top_k]

        # 2. Update Normative Knowledge (fitness-weighted cell frequencies)
        counts = np.zeros((self.n, self.n, self.n), dtype=np.float64)
        total_w = 0.0
        for fit, ind in accepted:
            w = 1.0 / (1.0 + fit)
            total_w += w
            for r in range(self.n):
                row = ind[r]
                f_row = self.fixed_mask[r]
                for c in range(self.n):
                    if not f_row[c]:
                        counts[r, c, row[c] - 1] += w

        if total_w > 0:
            freq = counts / total_w
            lr = self.learning_rate
            self.normative = (1.0 - lr) * self.normative + lr * freq

    def best_exemplar(self) -> Optional[List[List[int]]]:
        return self.situational[0][1] if self.situational else None


class CulturalSudokuSolver:
    """
    Cultural Algorithm Solver for Sudoku (4x4, 6x6, 9x9).

    Row-Permutation Encoding:
      - Fixed given cells are immutable.
      - Each row is a permutation of {1..N}, enforcing 0 row conflicts by construction.
      - Fitness = column duplicates + subgrid duplicates (minimization; 0 = solved).
    """

    def __init__(
        self,
        pop_size: int = 120,
        max_generations: int = 600,
        parent_selection: str = "tournament",      # tournament | roulette | rank | truncation
        crossover_method: str = "uniform",         # single_point | two_point | uniform
        mutation_method: str = "belief_guided",    # swap | inversion | belief_guided
        survivor_selection: str = "elitism",       # elitism | mu_plus_lambda | generational
        elitism_rate: float = 0.10,
        crossover_rate: float = 0.85,
        mutation_rate: float = 0.45,
        acceptance_rate: float = 0.20,
        influence_rate: float = 0.70,
        belief_enabled: bool = True,
        tournament_size: int = 4,
        stagnation_limit: int = 60,
        seed: Optional[int] = None,
        record_trace: bool = True,
        trace_stride: int = 5,
    ):
        self.pop_size = pop_size
        self.max_generations = max_generations
        self.parent_selection = parent_selection
        self.crossover_method = crossover_method
        self.mutation_method = mutation_method
        self.survivor_selection = survivor_selection
        self.elitism_rate = elitism_rate
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.acceptance_rate = acceptance_rate
        self.influence_rate = influence_rate
        self.belief_enabled = belief_enabled
        self.tournament_size = tournament_size
        self.stagnation_limit = stagnation_limit
        self.seed = seed
        self.record_trace = record_trace
        self.trace_stride = trace_stride

    def _prepare_puzzle(self, puzzle: List[List[int]]):
        n = len(puzzle)
        box_r, box_c = get_box_dims(n)
        fixed_mask = [[puzzle[r][c] != 0 for c in range(n)] for r in range(n)]
        mutable_cols: List[List[int]] = []
        missing_digits: List[List[int]] = []
        for r in range(n):
            m_cols = [c for c in range(n) if not fixed_mask[r][c]]
            present = {puzzle[r][c] for c in range(n) if fixed_mask[r][c]}
            m_digs = [d for d in range(1, n + 1) if d not in present]
            mutable_cols.append(m_cols)
            missing_digits.append(m_digs)
        return n, box_r, box_c, fixed_mask, mutable_cols, missing_digits

    @staticmethod
    def create_individual(
        puzzle: List[List[int]],
        mutable_cols: List[List[int]],
        missing_digits: List[List[int]],
        rng: random.Random,
    ) -> List[List[int]]:
        """Create one candidate solution with valid row permutations."""
        ind = [row[:] for row in puzzle]
        for r, cols in enumerate(mutable_cols):
            if cols:
                digs = missing_digits[r][:]
                rng.shuffle(digs)
                row = ind[r]
                for c, d in zip(cols, digs):
                    row[c] = d
        return ind

    @staticmethod
    def fitness(ind: List[List[int]], n: int, box_r: int, box_c: int) -> int:
        """Total column + subgrid duplicates (0 = valid Sudoku solution)."""
        conflicts = 0
        for c in range(n):
            seen = set()
            for r in range(n):
                seen.add(ind[r][c])
            conflicts += n - len(seen)
        for br in range(0, n, box_r):
            for bc in range(0, n, box_c):
                seen = set()
                for r in range(br, br + box_r):
                    row = ind[r]
                    for c in range(bc, bc + box_c):
                        seen.add(row[c])
                conflicts += n - len(seen)
        return conflicts

    @staticmethod
    def grade(fitness_values: List[int]) -> float:
        """Average population fitness."""
        return float(sum(fitness_values)) / max(1, len(fitness_values))

    def _select_parent(
        self,
        pop: List[List[List[int]]],
        fits: List[int],
        sorted_indices: List[int],
        rng: random.Random,
    ) -> List[List[int]]:
        m = len(pop)
        method = self.parent_selection

        if method == "tournament":
            k = min(self.tournament_size, m)
            best_idx = rng.randrange(m)
            best_f = fits[best_idx]
            for _ in range(k - 1):
                idx = rng.randrange(m)
                if fits[idx] < best_f:
                    best_idx = idx
                    best_f = fits[idx]
            return pop[best_idx]

        if method == "roulette":
            weights = [1.0 / (1.0 + f) for f in fits]
            total = sum(weights)
            pick = rng.uniform(0.0, total)
            acc = 0.0
            for idx, w in enumerate(weights):
                acc += w
                if acc >= pick:
                    return pop[idx]
            return pop[-1]

        if method == "rank":
            total = m * (m + 1) / 2.0
            pick = rng.uniform(0.0, total)
            acc = 0.0
            for pos in range(m):
                acc += m - pos
                if acc >= pick:
                    return pop[sorted_indices[pos]]
            return pop[sorted_indices[0]]

        if method == "truncation":
            cutoff = max(2, int(m * 0.25))
            return pop[sorted_indices[rng.randrange(cutoff)]]

        raise ValueError(f"Unknown parent_selection: {method}")

    def _crossover(
        self,
        p1: List[List[int]],
        p2: List[List[int]],
        n: int,
        rng: random.Random,
    ) -> Tuple[List[List[int]], List[List[int]]]:
        """Row-preserving crossover maintaining valid row permutations."""
        if rng.random() > self.crossover_rate:
            return [r[:] for r in p1], [r[:] for r in p2]

        method = self.crossover_method
        if method == "single_point":
            pt = rng.randint(1, n - 1)
            c1 = [r[:] for r in p1[:pt]] + [r[:] for r in p2[pt:]]
            c2 = [r[:] for r in p2[:pt]] + [r[:] for r in p1[pt:]]
        elif method == "two_point":
            a, b = sorted(rng.sample(range(1, n), 2)) if n > 2 else (1, n - 1)
            c1 = [r[:] for r in p1[:a]] + [r[:] for r in p2[a:b]] + [r[:] for r in p1[b:]]
            c2 = [r[:] for r in p2[:a]] + [r[:] for r in p1[a:b]] + [r[:] for r in p2[b:]]
        elif method == "uniform":
            c1, c2 = [], []
            for r in range(n):
                if rng.random() < 0.5:
                    c1.append(p1[r][:])
                    c2.append(p2[r][:])
                else:
                    c1.append(p2[r][:])
                    c2.append(p1[r][:])
        else:
            raise ValueError(f"Unknown crossover_method: {method}")

        return c1, c2

    @staticmethod
    def _cell_conflict(ind: List[List[int]], r: int, c: int, n: int, box_r: int, box_c: int) -> int:
        val = ind[r][c]
        cnt = -2  # subtract self twice (col + box)
        for i in range(n):
            if ind[i][c] == val:
                cnt += 1
        br = (r // box_r) * box_r
        bc = (c // box_c) * box_c
        for i in range(br, br + box_r):
            row = ind[i]
            for j in range(bc, bc + box_c):
                if row[j] == val:
                    cnt += 1
        return cnt

    def _mutate(
        self,
        ind: List[List[int]],
        n: int,
        box_r: int,
        box_c: int,
        mutable_cols: List[List[int]],
        valid_rows: List[int],
        belief: BeliefSpace,
        rng: random.Random,
    ) -> List[List[int]]:
        if not valid_rows or rng.random() > self.mutation_rate:
            return ind

        r = rng.choice(valid_rows)
        cols = mutable_cols[r]
        method = self.mutation_method

        if method == "inversion":
            i, j = sorted(rng.sample(range(len(cols)), 2))
            slice_cols = cols[i : j + 1]
            vals = [ind[r][c] for c in slice_cols]
            vals.reverse()
            for c, v in zip(slice_cols, vals):
                ind[r][c] = v
            return ind

        if method == "belief_guided" and self.belief_enabled and rng.random() < self.influence_rate:
            best_c1 = max(cols, key=lambda c: self._cell_conflict(ind, r, c, n, box_r, box_c))
            v1 = ind[r][best_c1]
            best_swap = None
            best_score = -1e9
            exemplar = belief.best_exemplar()
            norm = belief.normative

            for c2 in cols:
                if c2 == best_c1:
                    continue
                v2 = ind[r][c2]
                ind[r][best_c1], ind[r][c2] = v2, v1
                new_conf = (
                    self._cell_conflict(ind, r, best_c1, n, box_r, box_c)
                    + self._cell_conflict(ind, r, c2, n, box_r, box_c)
                )
                norm_bonus = norm[r, best_c1, v2 - 1] + norm[r, c2, v1 - 1]
                sit_bonus = 0.0
                if exemplar is not None:
                    if exemplar[r][best_c1] == v2:
                        sit_bonus += 0.30
                    if exemplar[r][c2] == v1:
                        sit_bonus += 0.30
                score = -2.5 * new_conf + norm_bonus + sit_bonus
                if score > best_score:
                    best_score = score
                    best_swap = c2
                ind[r][best_c1], ind[r][c2] = v1, v2

            if best_swap is not None:
                ind[r][best_c1], ind[r][best_swap] = ind[r][best_swap], ind[r][best_c1]
            return ind

        # Standard intra-row swap mutation
        c1, c2 = rng.sample(cols, 2)
        ind[r][c1], ind[r][c2] = ind[r][c2], ind[r][c1]
        return ind

    def solve(self, puzzle: List[List[int]]) -> CulturalResult:
        """Run the Cultural Algorithm to solve the Sudoku puzzle."""
        rng = random.Random(self.seed)
        n, box_r, box_c, fixed_mask, mutable_cols, missing_digits = self._prepare_puzzle(puzzle)
        valid_rows = [r for r in range(n) if len(mutable_cols[r]) >= 2]

        t0 = time.perf_counter()
        pop = [self.create_individual(puzzle, mutable_cols, missing_digits, rng) for _ in range(self.pop_size)]
        fits = [self.fitness(ind, n, box_r, box_c) for ind in pop]
        evaluations = len(pop)

        belief = BeliefSpace(n=n, fixed_mask=fixed_mask, top_k=5, learning_rate=0.35)
        best_history: List[int] = []
        avg_history: List[float] = []
        trace_snapshots: List[Tuple[int, int, List[List[int]]]] = []

        best_idx = min(range(len(pop)), key=lambda i: fits[i])
        global_best_fit = fits[best_idx]
        global_best_ind = [row[:] for row in pop[best_idx]]

        best_history.append(global_best_fit)
        avg_history.append(self.grade(fits))
        if self.record_trace:
            trace_snapshots.append((0, global_best_fit, [row[:] for row in global_best_ind]))

        stagnation = 0

        for gen in range(1, self.max_generations + 1):
            if global_best_fit == 0:
                break

            sorted_indices = sorted(range(len(pop)), key=lambda i: fits[i])

            # Acceptance Function -> update Belief Space
            if self.belief_enabled:
                n_accept = max(2, int(self.pop_size * self.acceptance_rate))
                accepted = [(fits[i], pop[i]) for i in sorted_indices[:n_accept]]
                belief.update(accepted)

            # Elites
            if self.survivor_selection == "elitism":
                n_elites = max(1, int(self.pop_size * self.elitism_rate)) if self.elitism_rate > 0 else 0
            else:
                n_elites = 0

            # Generate offspring
            offspring: List[List[List[int]]] = []
            target_offspring = (
                self.pop_size
                if self.survivor_selection == "mu_plus_lambda"
                else (self.pop_size - n_elites)
            )

            while len(offspring) < target_offspring:
                p1 = self._select_parent(pop, fits, sorted_indices, rng)
                p2 = self._select_parent(pop, fits, sorted_indices, rng)
                c1, c2 = self._crossover(p1, p2, n, rng)
                c1 = self._mutate(c1, n, box_r, box_c, mutable_cols, valid_rows, belief, rng)
                offspring.append(c1)
                if len(offspring) < target_offspring:
                    c2 = self._mutate(c2, n, box_r, box_c, mutable_cols, valid_rows, belief, rng)
                    offspring.append(c2)

            off_fits = [self.fitness(ind, n, box_r, box_c) for ind in offspring]
            evaluations += len(offspring)

            # Survivor Selection
            if self.survivor_selection == "mu_plus_lambda":
                combined_pop = pop + offspring
                combined_fits = fits + off_fits
                top_idx = sorted(range(len(combined_pop)), key=lambda i: combined_fits[i])[: self.pop_size]
                pop = [combined_pop[i] for i in top_idx]
                fits = [combined_fits[i] for i in top_idx]
            elif self.survivor_selection == "elitism" and n_elites > 0:
                elites = [[row[:] for row in pop[i]] for i in sorted_indices[:n_elites]]
                elite_fits = [fits[i] for i in sorted_indices[:n_elites]]
                pop = elites + offspring
                fits = elite_fits + off_fits
            else:
                pop = offspring
                fits = off_fits

            curr_best_idx = min(range(len(pop)), key=lambda i: fits[i])
            curr_best_fit = fits[curr_best_idx]
            if curr_best_fit < global_best_fit:
                global_best_fit = curr_best_fit
                global_best_ind = [row[:] for row in pop[curr_best_idx]]
                stagnation = 0
            else:
                stagnation += 1

            best_history.append(global_best_fit)
            avg_history.append(self.grade(fits))

            if self.record_trace and (gen % self.trace_stride == 0 or global_best_fit == 0):
                trace_snapshots.append((gen, global_best_fit, [row[:] for row in global_best_ind]))

            # Partial restart / diversification on stagnation
            if stagnation >= self.stagnation_limit and global_best_fit > 0:
                stagnation = 0
                sorted_now = sorted(range(len(pop)), key=lambda i: fits[i])
                keep = max(2, int(self.pop_size * 0.15))
                new_pop = [[row[:] for row in pop[i]] for i in sorted_now[:keep]]
                new_fits = [fits[i] for i in sorted_now[:keep]]
                while len(new_pop) < self.pop_size:
                    if self.belief_enabled and rng.random() < 0.45 and valid_rows:
                        cand = [row[:] for row in global_best_ind]
                        for _ in range(max(2, n // 2)):
                            r = rng.choice(valid_rows)
                            c1, c2 = rng.sample(mutable_cols[r], 2)
                            cand[r][c1], cand[r][c2] = cand[r][c2], cand[r][c1]
                    else:
                        cand = self.create_individual(puzzle, mutable_cols, missing_digits, rng)
                    new_pop.append(cand)
                    new_fits.append(self.fitness(cand, n, box_r, box_c))
                    evaluations += 1
                pop = new_pop
                fits = new_fits

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return CulturalResult(
            solved=(global_best_fit == 0),
            solution=global_best_ind,
            generations=len(best_history) - 1,
            evaluations=evaluations,
            final_conflicts=global_best_fit,
            elapsed_ms=elapsed_ms,
            best_fitness_history=best_history,
            avg_fitness_history=avg_history,
            trace_snapshots=trace_snapshots,
        )
