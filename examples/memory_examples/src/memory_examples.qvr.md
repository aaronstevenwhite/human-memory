# Memory examples

A memory model is tested against the whole record of an experimental task. The three modules of this client each place a model in a task and check the probabilities of its records.

- [Recognition and motor adaptation](memory_examples/experiments.qvr.md) computes the joint probability of two recognition responses to one incompletely stored event, which is $1/4$ for two "old" responses, and the record of an error-clamp experiment that ends on a response.
- [Remembering to act](memory_examples/prospective.qvr.md) computes the twelve response probabilities of a multinomial processing tree for event-based prospective memory.
- [Structured responses in cued recall](memory_examples/structured_recall.qvr.md) samples and scores recall responses that are omissions, single items or ordered pairs.

The examples demonstrate how the components are used. Each checks particular observables under one stated design, with parameter values chosen for exact arithmetic, and none fits a model to data or reproduces a published fit.

In the directory of the client, `qvr lock` followed by `qvr test --no-cache src` runs the checks in the literate modules, which compare exact rational values. `python -m pytest -q checks` runs the host-side check of the cued-recall example, which compares floating-point values with the default tolerances of `torch.testing.assert_close`. `qvr run --exact src/memory_examples/experiments.qvr.md recognition false` prints the probability of two "old" responses in the recognition task, which is $1/4$. `qvr run --exact src/memory_examples/experiments.qvr.md clamp 2` prints the outcome of the motor task as a raw QVR value, whose single path has `records` equal to `[0, 1/4]` and `weight` equal to one.

The entry module imports the first of these, so that loading the client runs its examples.

```qvr
import memory_examples.experiments
```
