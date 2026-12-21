# Cognitive Interface

Understanding a sentence or a scene draws on several cognitive systems at once, such as a parser, a memory and the visual system, and models of each are usually developed separately. To combine two such models, or to relate one to an experiment, each must state when information becomes available to it, so that its output at a time cannot depend on what happens later. `cognitive_interface` provides [QVR](https://quivers.dev/reference/qvr/) definitions for stating this and for running timed models in tasks that respond to them. It makes no assumptions about what a model represents.

The package is a [literate program](https://quivers.dev/reference/qvr/literate-modules/). Each module states its definitions mathematically beside the code, and the package example contains the tests that `qvr test` checks.

## Getting started

The package is a bridge between models of cognitive systems: it fixes how times and availability are represented, and each linked model remains responsible for its own claims. It requires Quivers 0.95 or later with the `layers` extra, on Python 3.14 or later, and depends on [`interaction`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/README.md), which computes the probabilities of a model's interaction with a task.

In a checkout of this workspace, set the `cognitive_interface` dependency of your project to the path of this package and run `qvr lock`. To use the registry name instead, run the following commands from the directory that contains your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.95'
qvr add @aaronstevenwhite.io/cognitive_interface
```

Then import `cognitive_interface` in a QVR module. The [first worked example](src/cognitive_interface/examples/active_perception.qvr.md) is a checked module that reads late reports, integrates a signal and runs a viewer through a task.

## Interface

The principal abstractions are an event with two times (when it occurred and when it became available), a process that is evaluated on the part of a history available at a time, and a timed step whose outcomes are weighted branches. A client chooses the type of times and the clock, the representation of a history, and the types of states, inputs, outputs and observations.

Every operation is pure. The only failures are those of a timed run, which returns a problem for an input that becomes available before the previous input or before it occurs, and otherwise the problems of `interaction`. The following table links the public modules and lists what each exports.

| Module | Main definitions | What they do |
|---|---|---|
| [`cognitive_interface`](src/cognitive_interface.qvr.md) | `Clock`, `Event`, `prefix`, `Process`, `query`, `HistoryCut`, `Observe` | events with the times at which they occurred and became available, and a model evaluated on the information available at a time, $F(t, h\vert_t)$ |
| [`cognitive_interface.finite`](src/cognitive_interface/finite.qvr.md) | `Step`, `Branch`, `Protocol`, `Path`, `run`, `Problem`, `ClockProblem` | the probability of every path, with its times, when a model with finitely many outcomes at each step interacts with a task |
| [`cognitive_interface.composition`](src/cognitive_interface/composition.qvr.md) | None | the conditions under which models can be combined and one model can replace another |
| [`cognitive_interface.adapters`](src/cognitive_interface/adapters.qvr.md) | None | what an adapter must state to connect a grammar, a semantic theory or a parser to this interface |

A model can define a history of events, samples or continuous signals. `HistoryCut` states the equation that restricting a history more than once must satisfy, and `Observe` uses a provider's restriction to run the same `Process` and `query` interface for each representation. Quivers checks the equation exhaustively for a provider with finite, enumerable carriers and records it as assumed otherwise. The finite module handles models whose timed inputs and outputs are discrete events.

Two modules are conceptual. [Composing cognitive models](src/cognitive_interface/composition.qvr.md) states what a model must specify to be combined with others, and when one model can replace another. [Connecting a model](src/cognitive_interface/adapters.qvr.md) discusses how a grammar, a semantic theory or a parser can be related to this interface. The [example client](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/memory_examples/src/memory_examples.qvr.md) of this workspace combines memory models with tasks. It includes no grammar, parser or semantic theory, so the discussion of those theories below describes what an adapter would have to state and is not backed by a checked example in this workspace.

## Examples

- [An example of active perception](src/cognitive_interface/examples/active_perception.qvr.md) reads reports that arrive late, integrates a continuous signal, and models a viewer whose eye movements determine when the next picture is seen. The sum of the available reports is 1 at time 1 and 11 at time 2, and the viewer's expected report of elapsed time is $5/4$.

## Checks

From this directory, the following commands resolve the dependencies, build the package and run every `test` in the literate modules.

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```

All of the package's tests are in the example. They compare values with `exactly`, so they have no numerical tolerance, and they establish the stated values for the listed cases: the reports available at two times, the integral of a signal at two times, the nesting equation of `HistoryCut` on one pair of cuts for each of two providers, the expected record and the truncated mass of the viewer's task, a clock rejected under each of the two conditions with an admitted control, and two properties of composed laws. At the workspace root, `qvr ci source --member cognitive_interface` stages the dependencies and runs the same checks.

## Versions

The manifest gives version 0.1.0, requires Quivers 0.95 or later and depends on `interaction` 0.1.0. The workspace's continuous integration checks the package against Quivers 0.95.0 on Python 3.14. The registry name is `@aaronstevenwhite.io/cognitive_interface`. See the [changelog](CHANGELOG.md) for the changes in each version.

## License

The package is distributed under the MIT License. The [license file](LICENSE) names Aaron Steven White as the copyright holder.
