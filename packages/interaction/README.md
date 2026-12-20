# Interaction

In many experiments, the next input depends on the participant's last response, and so the probability of a record depends on a model of the participant and on the task together. `interaction` provides [QVR](https://quivers.dev/reference/qvr/) definitions that describe the two separately and compute the probability of every record exactly, for models with finitely many possibilities at each step.

The package is a [literate program](https://quivers.dev/reference/qvr/literate-modules/). Its modules state the definitions mathematically and include examples that `qvr test` checks.

## Getting started

Use Quivers >=0.91 with its `layers` extra. In a local project, set the `interaction` dependency to the path of this package before running `qvr lock`. Import `interaction` in a QVR module. The [first worked example](src/interaction/examples/weighted_response.qvr.md) contains a runnable QVR test.

## Interface

| Module | Definitions | What they compute |
|---|---|---|
| [`interaction`](src/interaction.qvr.md) | `Branch`, `Step` | the joint law $K(s', a \mid s, i)$ of the next state and the action, as weighted branches |
| | `normalize`, `bind`, `replace`, `mass` | normalization, sequential composition $K \mathbin{;} L$, interruption with probability $q$, and the weight of a condition |
| [`interaction.runs`](src/interaction/runs.qvr.md) | `Protocol`, `run` | every path of a model through a task, with probability $\prod_n K(s_{n+1}, a_n \mid s_n, i_n)$ |
| | `probability` | the total probability of the paths that satisfy a condition |

### Add to a QVR project

Install Quivers with the `layers` extra using Python 3.14 or later, and run `qvr add` from the directory containing your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.91'
qvr add @aaronstevenwhite.io/interaction
```

It depends only on the standard library of Quivers.

The [references](README.md) list the published sources that the modules cite.

### Related packages

- The [examples in experimental tasks](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/README.md) of this workspace use these definitions with models from `memory_mechanisms` in recognition, motor adaptation, and prospective memory.
- `cognitive_interface` adds times to the inputs, outputs, and observations in its module [`cognitive_interface.finite`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/cognitive_interface/src/cognitive_interface/finite.qvr.md).

### Run the tests

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```

## Examples

- [Reading a weighted response](src/interaction/examples/weighted_response.qvr.md) A step has two possible actions. The mass of the selected action is its branch weight.

## Checks

Run `qvr ci source --member interaction` at the workspace root to stage dependencies and check this package. With a lockfile in this package, `qvr test --no-cache src` runs the literate checks.

## Versions

The manifest identifies version 0.1.0. See the [changelog](CHANGELOG.md) for changes and migration notes.

## License

[Package license](LICENSE).
