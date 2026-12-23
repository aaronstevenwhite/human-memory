# Interaction

In many experiments the next input depends on the participant's last response, and so the probability of a record depends on a model of the participant and on the task together. `interaction` provides [QVR](https://quivers.dev/reference/qvr/) definitions that describe the two separately and compute the probability of every record exactly, for models with finitely many possibilities at each step.

The package is a [literate program](https://quivers.dev/reference/qvr/literate-modules/). Its modules state each definition mathematically beside the code and include examples that `qvr test` checks.

## Getting started

The package supplies the task machinery only: the model's step and the task's protocol are written by the client. It requires Quivers 0.95 or later with the `layers` extra, on Python 3.14 or later, and depends only on the standard library of Quivers.

In a checkout of this workspace, set the `interaction` dependency of your project to the path of this package and run `qvr lock`. To use the registry name instead, run the following commands from the directory that contains your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.95'
qvr add @aaronstevenwhite.io/interaction
```

Then import `interaction` in a QVR module. The [first worked example](src/interaction/examples/weighted_response.qvr.md) is a checked module that builds a law of two branches and reads off the probability of one action.

## Interface

The principal abstraction is a step, a function from a state and an input to a finite list of weighted branches, each holding a next state and an action. A task is a protocol that offers each input and receives each action. The client chooses the types of states, inputs, actions, observations and model-specific problems; the package fixes how weights are validated, normalized and multiplied along a path.

A run that is not a law stops with an error. A program refuses a law with a negative or nonfinite weight or a total weight of zero when it runs. A relation refuses an arc weight that is negative or nonfinite, a record with a symbol outside its alphabet, and a record beyond the limits of `std.strings`. The following table links the two public modules and lists what each exports.

| Module | Definitions | What they compute |
|---|---|---|
| [`interaction`](src/interaction.qvr.md) | `Branch`, `Step`, `Problem` | the joint law $K(s', a \mid s, i)$ of the next state and the action, as weighted branches, and the reasons a probability can be undefined |
| | `normalize`, `bind`, `replace`, `mass` | normalization, sequential composition $K \mathbin{;} L$, interruption with probability $q$, and the weight of a condition |
| [`interaction.runs`](src/interaction/runs.qvr.md) | `Protocol`, `End`, `Path`, `run` | every path of a model through a task, with probability $\prod_n K(s_{n+1}, a_n \mid s_n, i_n)$ and a mark for whether the task ended or the horizon was reached |
| | `probability` | the total probability of the paths that satisfy a condition |

If no step reports a problem, the path probabilities that `run` returns sum to one up to floating-point rounding. Paths that reach the same state are not merged, so the number of paths can grow exponentially with the horizon. The module [`interaction`](src/interaction.qvr.md#references) lists the one published source that the package cites.

- The [examples in experimental tasks](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples.qvr.md) of this workspace use these definitions with models from `memory_mechanisms` in recognition, motor adaptation and prospective memory.
- `cognitive_interface` adds times to the inputs, outputs and observations in its module [`cognitive_interface.finite`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/cognitive_interface/src/cognitive_interface/finite.qvr.md).

## Examples

- [Reading a weighted response](src/interaction/examples/weighted_response.qvr.md) computes the probability that a law of two weighted branches assigns to one action. The mass of the recall action equals its branch weight, $3/4$.

## Checks

From this directory, the following commands resolve the dependencies, build the package and run every `test` in the literate modules.

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```

The tests compare probabilities in double precision to within $10^{-15}$, and they compare a probability of zero exactly. They establish the stated values for the listed cases. In [`interaction`](src/interaction.qvr.md), the cases are a composed probability of $5/16$, the three probabilities of an interrupted law with its boundary cases $q = 1$ and $q = 0$, and a task that reads the response to its own offer, whose records have total probability two. In [`interaction.runs`](src/interaction/runs.qvr.md), the cases are the four records of the attempts task with a horizon of three, three of those records at a second rate, and three records that the task cannot produce.

A QVR test cannot require a run to stop with an error, so `checks/test_refusals.py` drives those runs with `pytest`. It requires an error for an interruption probability outside $[0, 1]$, a gate whose weights total zero, a gate with an infinite weight, the attempts task at a rate of $3/2$, a record with an unknown symbol, and a record of 4000 symbols. It also requires the empty record, a record of 2000 symbols, a valid interruption, and the sequential composition to run. The runs that no module of the package states are in the fixture package `interaction_refusals` under `checks/fixtures`, which has its own `qvr.toml`, because `qvr test` in a package cannot test a module outside that package's namespace. At the workspace root, `qvr ci source --member interaction` stages the dependencies and runs the same checks.

## Versions

The manifest gives version 0.1.0 and requires Quivers 0.95 or later. The workspace's continuous integration checks the package against Quivers 0.95.0 on Python 3.14. The registry name is `@aaronstevenwhite.io/interaction`. See the [changelog](CHANGELOG.md) for the changes in each version.

## License

The package is distributed under the MIT License. The [license file](LICENSE) names Aaron Steven White as the copyright holder.
