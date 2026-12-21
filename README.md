# Replay Divergence Check

Compare two saved numeric replays, one observation vector per step. Report the first differing coordinate, or flag an extra/missing step even when all shared steps match. A loop over `zip(left, right)` alone quietly ignores the longer trace's tail.

```sh
python replay_check.py original.json replay.json --atol 0.000001
python -m unittest -v
```

Both inputs are UTF-8 JSON arrays such as `[[0.5,1.0],[0.5,1.2]]`. Keep the seed, input actions, sampling points, and coordinate order the same. Set absolute tolerance from your model, not from the measured error. Output uses one-based steps and zero-based coordinates. Exit 0 matches; 1 differs; 2 is invalid input. Python 3.9+, standard library only.

[panda-gym #109](https://github.com/qgallouedec/panda-gym/issues/109) illustrates why this check is useful: a shared simulation can make replay observations drift. The tests use synthetic traces (one drifts by 0.3459; another ends early). This compares observations only: it neither runs panda-gym nor determines why two traces diverged. A match does not prove that two runs have independent state.
