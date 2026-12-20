# Memory models in experimental tasks

An experiment on memory records a sequence of responses, and in many designs what the participant is shown next depends on the responses so far. These examples place models from [`memory_mechanisms`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/README.md) in such tasks and use [`interaction`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/README.md) to compute the probability of every record. Each module specifies the task, the parameters, and what is recorded, and its tests check the resulting probabilities.

- [Recognition and motor adaptation](src/memory_examples/experiments.qvr.md): two recognition tests that depend on the same incompletely stored event, and a motor adaptation experiment that ends when a response meets a condition.
- [Remembering to act](src/memory_examples/prospective.qvr.md): a multinomial processing tree for event-based prospective memory, with all twelve response probabilities.
- [Structured responses in cued recall](src/memory_examples/structured_recall.qvr.md) uses a native encoder and decoder to sample and score omissions, single items, and ordered pairs.

The example of [recall across sessions](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/src/memory_mechanisms/examples/fact_recall.qvr.md) needs only `memory_mechanisms` and is part of that package.

## Run the tests

With Quivers 0.91 installed, run these commands from this directory. The first `qvr run` command prints the probability of two "old" responses in the recognition task, which is $1/4$. The second prints the outcome of the motor task as a raw QVR value: its single path has `records` equal to `[0, 1/4]` and `weight` equal to one.

```sh
qvr lock
qvr test --no-cache src
python -m pytest -q checks
qvr run --exact src/memory_examples/experiments.qvr.md recognition false
qvr run --exact src/memory_examples/experiments.qvr.md clamp 2
```
