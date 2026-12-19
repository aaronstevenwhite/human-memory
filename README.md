# Memory

Experiments on human memory ask people to learn something and later to recognize it, recall it, or act on it. Theories of memory differ in what they say is stored and how it is retrieved, but an experiment observes only the responses, and two theories that store different things can predict the same ones. To compare theories, we thus need to compute what each predicts for everything that an experiment records.

This workspace provides [QVR](https://quivers.dev/reference/qvr/) packages for doing so. One has the operations from which models of memory are built, one runs a model through a task that responds to it, and one states when information becomes available, so that a model of memory can be connected to models of other cognitive systems, such as a parser. Each can be installed separately.

The packages are [literate programs](https://quivers.dev/reference/qvr/literate-modules/). Each module states its definitions mathematically and gives the source of each, and `qvr test` checks the examples.

## Packages

| Package | What it provides |
|---|---|
| [`human_memory`](packages/human_memory/README.md) | associations, traces, temporal context, interference, motor adaptation, and response rules |
| [`interaction`](packages/interaction/README.md) | the probability of every record that a model can produce in a task, including tasks that respond to the participant |
| [`cognitive_interface`](packages/cognitive_interface/README.md) | timed information and the part of it available at each moment, for connecting models of different systems |

`cognitive_interface` depends on `interaction`, and `human_memory` and `interaction` depend only on the standard library of Quivers.

## Examples

Each package includes examples that need only the package and its dependencies. The [examples across packages](examples/README.md) combine them: models from `human_memory` in experimental tasks run by `interaction`.

## Use a package

Install Quivers with the `layers` extra using Python 3.14 or later, and run `qvr add` with the name of a package from the directory containing your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.91'
qvr add @aaronstevenwhite.io/human_memory
```

The [release guide](RELEASING.md) describes how versions are checked and published.

[MIT license](LICENSE)
