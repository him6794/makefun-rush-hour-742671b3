# Rush Hour Blitz: Fewest-Move Car Escape Solver

My entry for make.fun's
[Rush Hour Blitz: Fewest-Move Car Escape Solver](https://make.fun/bounty/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3)
($22.09 pool, top 5).

[![make.fun · u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3](https://make.fun/badge/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3.svg)](https://make.fun/bounty/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3)
[![rank](https://make.fun/badge/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3/him6794/makefun-rush-hour-742671b3/rank.svg)](https://make.fun/bounty/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3)
[![reward](https://make.fun/badge/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3/him6794/makefun-rush-hour-742671b3/reward.svg)](https://make.fun/bounty/u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-rush-hour-blitz-fewest-move-car-escape-742671b3)

## Approach

`main.py` solves each 6×6 puzzle with A*: a position is the
tuple of vehicle head cells, and the heuristic counts the
distinct vehicles standing on A's row to the right of A —
each must slide at least once before A can pass, so the
bound is admissible. Moves slide one vehicle one cell into
the empty cell ahead of it. It reads each `/input/<id>.in`
and writes `/output/<id>.out`, honouring `MAKEFUN_INPUT_DIR`
/ `MAKEFUN_OUTPUT_DIR`. Verified against all 3 public
examples (the practice file solves in ~0.3 s). License: MIT —
see `LICENSE`.
