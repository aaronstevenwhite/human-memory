# Human Memory

Theories of human memory make claims about what is stored, how it is retrieved, and how it changes, but an experiment records only responses. Two theories that store different things can thus predict the same responses in one experiment and different responses in another. `human_memory` provides [QVR](https://quivers.dev/reference/qvr/) programs for the operations that such theories share, such as the sum of stored traces weighted by their match to a cue, so that theories built from them can be compared on the same predictions.

The package is a [literate program](https://quivers.dev/reference/qvr/literate-modules/). Each module states its definitions mathematically, gives the source of each, and includes examples that `qvr test` checks.

## Add to a QVR project

Install Quivers with the `layers` extra using Python 3.14 or later, and run `qvr add` from the directory containing your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.91'
qvr add @aaronstevenwhite.io/human_memory
```

It depends only on the standard library of Quivers. To compute the probability of a whole experimental record, combine it with [`interaction`](https://github.com/aaronstevenwhite/memory/blob/main/packages/interaction/README.md), which runs a model through a task that can respond to it.

## What the package provides

| Module | Main definitions | What they compute |
|---|---|---|
| [`human_memory.association`](src/human_memory/association.qvr.md) | `pool`, `bind`, `read`, `bind_binary`, `update_site` | sums of traces weighted by their match to a cue; association matrices; the binary attractor network of Hopfield (1982) |
| [`human_memory.traces`](src/human_memory/traces.qvr.md) | `echo`, `masked`, `base_level` | the MINERVA 2 echo; base-level activation $\log \sum_i t_i^{-d}$ in ACT-R |
| [`human_memory.context`](src/human_memory/context.qvr.md) | `drift`, `contexts`, `unit` | gradual change in temporal context, one input at a time or over a list |
| [`human_memory.interference`](src/human_memory/interference.qvr.md) | `encode`, `activation`, `choice_probabilities`, `gumbel_probabilities` | binding and interference in working memory |
| [`human_memory.motor`](src/human_memory/motor.qvr.md) | `expression`, `update`, `adapt` | motor adaptation with several rates of learning, one trial at a time or over a schedule |
| [`human_memory.choice`](src/human_memory/choice.qvr.md) | `rating`, `threshold_probability` | responses based on criteria and on noisy thresholds |

The [API reference](docs/API.md) lists every exported definition with its signature, and the [references](REFERENCES.md) list the published sources of the models.

## Examples

The [example of recall across sessions](src/human_memory/examples/fact_recall.qvr.md) combines base-level activation with a noisy threshold to predict recall after a delay between sessions. The [examples in experimental tasks](https://github.com/aaronstevenwhite/memory/blob/main/examples/trials/README.md), in the workspace, use `interaction` to compute the probabilities of whole records in recognition, motor adaptation, and prospective memory.

## Relations among models

The documents in `docs` ask when one model of memory can replace another without changing any prediction, and they apply the answer to published models.

- [Reductions between models](docs/REDUCTIONS.md) states two conditions under which a replacement preserves the probability of every record, and it applies them to the models that the package implements.
- [Coverage](docs/COVERAGE.md) lists published models with the observations for which such a replacement holds, and the [model audit](docs/MODEL_AUDIT.md) derives each entry. The [survey](docs/SURVEY.md) describes how the models were selected.
- [Summaries of memory for retrieval](docs/SHARED_STRUCTURE.md) derives summaries of fixed size for three retrieval models, including one of retrieval during parsing. [Composing cognitive models](https://github.com/aaronstevenwhite/memory/blob/main/packages/cognitive_interface/COMPOSITION.md) states how a memory is combined with a parser and a task.
- [Checking the package](docs/VERIFICATION.md) describes what the tests show.

## Run the tests

From this directory, run

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```
