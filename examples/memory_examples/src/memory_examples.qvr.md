# Memory examples

A memory model is tested against the whole record of an experimental task. The modules of this client each place a model in a task and check the probabilities of its records.

- [Recognition and motor adaptation](memory_examples/experiments.qvr.md) computes the joint probability of two recognition responses to one incompletely stored event, which is $1/4$ for two "old" responses, and the record of an error-clamp experiment that ends on a response.
- [Remembering to act](memory_examples/prospective.qvr.md) computes the twelve response probabilities of a multinomial processing tree for event-based prospective memory, and the race readouts of PMDC and Delay Theory.
- [Structured responses in cued recall](memory_examples/structured_recall.qvr.md) samples and scores recall responses that are omissions, single items or ordered pairs.
- [Savings and temporal distinctiveness](memory_examples/forgetting.qvr.md) checks the Memory Chain Model, the savings functional and the recall summaries of SIMPLE.
- [Rehearsal buffers and continuous report](memory_examples/short_term.qvr.md) checks the buffer experiments of Atkinson and Shiffrin and the report laws of slots, slots plus averaging and variable precision.
- [Recognition by recollection and by likelihood](memory_examples/recognition.qvr.md) checks the dual-process model and REM.1.
- [Buffers, searches and positional codes in recall](memory_examples/recall.qvr.md) checks the recall models of Atkinson and Shiffrin and the Start-End Model.
- [Context drift and dynamic retrieval](memory_examples/episodic.qvr.md) checks TCM and TCM-DR.
- [Random walks on a semantic network](memory_examples/semantic.qvr.md) checks the network walks of Abbott, Austerweil and Griffiths.
- [Synaptic cascades and systems consolidation](memory_examples/consolidation.qvr.md) checks the synaptic cascade and the simplified consolidation model.
- [Contextual inference and the instance race](memory_examples/motor.qvr.md) checks the COIN filter, its channel and single-trial cases and franchise prior, and the instance race.

The examples demonstrate how the components are used. Each checks particular observables under one stated design, and each page says which of its values come from the publication and which from a calculation of our own. None fits a model to data.

In the directory of the client, `qvr lock` followed by `qvr test --no-cache src` runs the checks in the literate modules, which compare exact rational values. `python -m pytest -q checks` runs the host-side check of the cued-recall example, which compares floating-point values with the default tolerances of `torch.testing.assert_close`. `qvr run --exact src/memory_examples/experiments.qvr.md recognition false` prints the probability of two "old" responses in the recognition task, which is $1/4$. `qvr run --exact src/memory_examples/experiments.qvr.md clamp 2` prints the outcome of the motor task as a raw QVR value, whose single path has `records` equal to `[0, 1/4]` and `weight` equal to one.

The entry module imports the first of these, so that loading the client runs its examples.

```qvr
import memory_examples.experiments
```
