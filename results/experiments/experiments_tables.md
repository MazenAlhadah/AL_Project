# Operator & parameter experiments (one factor at a time)

Puzzles: 6x6 Hard + 9x9 Easy + 9x9 Medium (3 each). Baseline GA: tournament(k=3), uniform_row crossover 0.9, swap mutation 0.1, pop 50, elitism 2, 300 generations. Baseline MA = GA + targeted local search (5 steps).


## GA - selection

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| tournament | 27 | 44.4 | 195.9 | 9493 | 0.317 | 2.26 |
| roulette | 27 | 29.6 | 234.4 | 11343 | 0.387 | 2.59 |
| rank | 27 | 33.3 | 221.9 | 10743 | 0.400 | 2.56 |

## GA - crossover

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| uniform_row | 27 | 44.4 | 195.9 | 9493 | 0.310 | 2.26 |
| single_point_row | 27 | 29.6 | 224.5 | 10873 | 0.349 | 2.67 |
| two_point_row | 27 | 37.0 | 206.8 | 10022 | 0.411 | 2.44 |

## GA - mutation

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| swap | 27 | 44.4 | 195.9 | 9493 | 0.352 | 2.26 |
| inversion | 27 | 22.2 | 244.1 | 11820 | 0.439 | 3.96 |

## GA - mutation_rate

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 0.02 | 27 | 22.2 | 252.5 | 12219 | 0.394 | 3.78 |
| 0.1 | 27 | 44.4 | 195.9 | 9493 | 0.301 | 2.26 |
| 0.3 | 27 | 29.6 | 243.1 | 11766 | 0.415 | 2.59 |

## GA - population

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 20 | 27 | 22.2 | 248.0 | 4506 | 0.163 | 3.44 |
| 50 | 27 | 44.4 | 195.9 | 9493 | 0.303 | 2.26 |
| 100 | 27 | 40.7 | 186.4 | 18444 | 0.612 | 1.81 |
| 200 | 27 | 63.0 | 127.7 | 25600 | 0.941 | 1.04 |

## GA - elitism

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 0 | 27 | 44.4 | 187.7 | 9467 | 0.464 | 1.85 |
| 2 | 27 | 44.4 | 195.9 | 9493 | 0.522 | 2.26 |
| 10 | 27 | 18.5 | 250.1 | 10114 | 0.471 | 3.41 |

## GA - survivors

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| elitism | 27 | 44.4 | 195.9 | 9493 | 0.431 | 2.26 |
| mu_plus_lambda | 27 | 33.3 | 220.6 | 11130 | 0.652 | 3.26 |

## MA - ls_steps

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 27 | 55.6 | 151.1 | 14670 | 0.666 | 1.85 |
| 5 | 27 | 70.4 | 103.3 | 30186 | 1.107 | 0.67 |
| 10 | 27 | 85.2 | 49.4 | 26770 | 1.568 | 0.30 |
| 20 | 27 | 88.9 | 35.1 | 36581 | 1.245 | 0.22 |

## MA - ls_type

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| random | 27 | 59.3 | 131.0 | 38182 | 1.273 | 1.52 |
| targeted | 27 | 70.4 | 103.3 | 30186 | 1.163 | 0.67 |

## MA - ls_rate

| Setting | Runs | Success % | Avg generations | Avg evaluations | Avg time (s) | Avg final conflicts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 0.25 | 27 | 66.7 | 114.3 | 12521 | 0.470 | 1.15 |
| 0.5 | 27 | 77.8 | 76.7 | 13147 | 0.482 | 0.70 |
| 1.0 | 27 | 70.4 | 103.3 | 30186 | 0.924 | 0.67 |
