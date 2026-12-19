# Cognitive Interface

Understanding a sentence or a scene draws on several cognitive systems at once, such as a parser, a memory, and the visual system, and models of each are usually developed separately. To combine two such models, or to relate one to an experiment, each must state when information becomes available to it, so that its output at a time cannot depend on what happens later. `cognitive_interface` provides [QVR](https://quivers.dev/reference/qvr/) definitions for stating this and for running timed models in tasks that respond to them. It makes no assumptions about what a model represents.

The package is a [literate program](https://quivers.dev/reference/qvr/literate-modules/). Each module states its definitions mathematically and includes examples that `qvr test` checks.

## Add to a QVR project

Install Quivers with the `layers` extra using Python 3.14 or later, and run `qvr add` from the directory containing your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.91'
qvr add @aaronstevenwhite.io/cognitive_interface
```

It depends on [`interaction`](https://github.com/aaronstevenwhite/memory/blob/main/packages/interaction/README.md), which computes the probabilities of a model's interaction with a task.

## What the package provides

| Module | Main definitions | What they do |
|---|---|---|
| [`cognitive_interface`](src/cognitive_interface.qvr.md) | `Clock`, `Event`, `Process`, `prefix`, `query` | events with the times at which they occurred and became available, and a model evaluated on the information available at a time, $F(t, h\vert_t)$ |
| [`cognitive_interface.finite`](src/cognitive_interface/finite.qvr.md) | `Step`, `Protocol`, `Path`, `run` | the probability of every path, with its times, when a model with finitely many outcomes at each step interacts with a task |

A history need not be a list of events. A model with continuous dynamics can define its own histories and their restriction to a time, or it can use its own dynamics between the inputs of the finite module.

## Examples

The [example of active perception](src/cognitive_interface/examples/active_perception.qvr.md) reads reports that arrive late, integrates a continuous signal, and models a viewer whose eye movements determine when the next picture is seen.

[Composing cognitive models](COMPOSITION.md) states what a model must specify to be combined with others, and when one model can replace another. [Connecting a model](ADAPTERS.md) discusses how a grammar, a semantic theory, or a parser can be related to this interface. The [examples across packages](https://github.com/aaronstevenwhite/memory/blob/main/examples/README.md) of this workspace do so for minimalist and type-logical grammars, an incremental parser, and two theories of discourse, and they give the commands to run them.

## Run the tests

From this directory, run

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```
