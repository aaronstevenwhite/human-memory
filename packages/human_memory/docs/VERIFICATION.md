# Checking the package

## Running the tests

With Quivers 0.91 installed, run these commands from the package directory. They test the modules and the [example of recall across sessions](../src/human_memory/examples/fact_recall.qvr.md).

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```

The [examples in experimental tasks](https://github.com/aaronstevenwhite/memory/blob/main/examples/trials/README.md), which also use `interaction`, are in the workspace, and their README gives the commands that run them.

## What the tests show

Expected values are calculated from the published equations, independently of the package, and they are small enough to check by hand. Probabilities of paths, the motor model, and the prospective-memory task are compared as exact rational numbers. Outer products and matrix products are computed in floating point, so the tests of association and interference allow an error of $10^{-14}$.

A test covers the parameters and inputs that it states. None of the tests fits a model to the responses of participants. The [coverage table](COVERAGE.md) marks which reductions have a test in QVR and which are derived only on paper.

## Values worked in the model audit

The [model audit](MODEL_AUDIT.md) also gives numerical values for several derivations that the package does not test, so that a reader can check them against an implementation of their own.

- For the rehearsal buffer of Atkinson and Shiffrin, the lag-one accuracy in Experiment 1 at the published parameters.
- For the COIN model, the first commands of two channel trials and their common limit.
- For Prospective Memory Decision Control, the joint probabilities of the three responses in one latency bin at one parameter vector.
- For REM and SIMPLE, the recognition odds of Fig. 1 and the recall summaries of Table A1, calculated from the published parameters.

## API reference

[`API.md`](API.md) is generated from the source by this command, run from the package directory.

```sh
qvr doc human_memory.association human_memory.choice human_memory.context human_memory.traces human_memory.motor human_memory.interference
```
