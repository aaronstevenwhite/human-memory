# Memory mechanisms

Theories of human memory make claims about what is stored, how it is retrieved, and how it changes, but an experiment records only responses. Two theories that store different things can thus predict the same responses in one experiment and different responses in another. `memory_mechanisms` provides [QVR](https://quivers.dev/reference/qvr/) programs for operations that many such theories share, such as the sum of stored traces weighted by their match to a cue, so that theories built from those operations can be compared on the same predictions.

The package is a [literate program](https://quivers.dev/reference/qvr/literate-modules/). Each module states its definitions mathematically, gives the source of each, and includes examples that `qvr test` checks.

Most of the published models discussed below are covered only in part. A test in a module supports a claim about one operation at the parameters of that test, and a derivation in the literate pages supports a claim about one stated experiment under stated restrictions. Neither reproduces a published fit, and the [coverage tables](src/memory_mechanisms/coverage.qvr.md) say which kind of support each model has.

## Getting started

Use Quivers >=0.91 with its `layers` extra and Python 3.14 or later. The following commands install Quivers and add the package from the registry; run `qvr add` from the directory that contains the `qvr.toml` of your project.

```sh
python -m pip install 'quivers[layers]>=0.91'
qvr add @aaronstevenwhite.io/memory_mechanisms
```

In a checkout of the workspace, set the `memory_mechanisms` dependency of a local project to the path of this package before running `qvr lock`, and then import `memory_mechanisms` in a QVR module. The package depends only on the standard library of Quivers. The [first worked example](src/memory_mechanisms/examples/fact_recall.qvr.md) contains a runnable QVR test.

To compute the probability of a whole experimental record, combine the package with [`interaction`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/README.md), which runs a model through a task that can respond to it.

## Interface

The package exports pure computations over tensors and lists. None has an effect, and each takes its parameters (gains, decay rates, criteria, thresholds) as arguments, so a client chooses every parameter value and every stored pattern. The table below links each public module in the order of the manifest and states its role.

| Module | Role |
| --- | --- |
| [`memory_mechanisms`](src/memory_mechanisms.qvr.md) | The root module, which re-exports `memory_mechanisms.association` and lists the works that the package cites. |
| [`memory_mechanisms.association`](src/memory_mechanisms/association.qvr.md) | Cue-weighted sums over stored traces, outer-product association matrices, and binary Hopfield networks for storing and completing patterns. |
| [`memory_mechanisms.choice`](src/memory_mechanisms/choice.qvr.md) | Two response rules: confidence ratings from ordered criteria, and the logistic retrieval probability of ACT-R given activation and threshold. |
| [`memory_mechanisms.context`](src/memory_mechanisms/context.qvr.md) | Drift of a unit-length context vector, as in the temporal context model, each time an item is studied or recalled. |
| [`memory_mechanisms.traces`](src/memory_mechanisms/traces.qvr.md) | Multiple-trace computations: the MINERVA 2 echo for familiarity and cued recall, feature masking, and base-level activation in ACT-R. |
| [`memory_mechanisms.motor`](src/memory_mechanisms/motor.qvr.md) | Multi-rate state-space updates for motor adaptation, in which each process retains part of its state and learns from trial error. |
| [`memory_mechanisms.interference`](src/memory_mechanisms/interference.qvr.md) | Item-context bindings, cued activations, and proportional or Gumbel choice rules for direct retrieval in an interference model of working memory. |
| [`memory_mechanisms.reductions`](src/memory_mechanisms/reductions.qvr.md) | Two conditions under which replacing one model of memory by another preserves the probability of every record, argued on paper. |
| [`memory_mechanisms.summaries`](src/memory_mechanisms/summaries.qvr.md) | Summaries of fixed size that preserve the predictions of three retrieval models, including retrieval during parsing, derived on paper. |
| [`memory_mechanisms.coverage`](src/memory_mechanisms/coverage.qvr.md) | The status terms of the model coverage tables and the method of the primary model audit. |
| [`memory_mechanisms.coverage.short_term_memory`](src/memory_mechanisms/coverage/short_term_memory.qvr.md) | The coverage table and the model audit for short-term and working memory. |
| [`memory_mechanisms.coverage.episodic_memory`](src/memory_mechanisms/coverage/episodic_memory.qvr.md) | The coverage table and the model audit for episodic and contextual memory. |
| [`memory_mechanisms.coverage.semantic_memory`](src/memory_mechanisms/coverage/semantic_memory.qvr.md) | The coverage table and the model audit for semantic and associative memory. |
| [`memory_mechanisms.coverage.recognition`](src/memory_mechanisms/coverage/recognition.qvr.md) | The coverage table and the model audit for recognition. |
| [`memory_mechanisms.coverage.recall`](src/memory_mechanisms/coverage/recall.qvr.md) | The coverage table and the model audit for free recall, cued recall, and serial order. |
| [`memory_mechanisms.coverage.forgetting`](src/memory_mechanisms/coverage/forgetting.qvr.md) | The coverage table and the model audit for retrieval and forgetting. |
| [`memory_mechanisms.coverage.consolidation`](src/memory_mechanisms/coverage/consolidation.qvr.md) | The coverage table and the model audit for consolidation and neural mechanisms. |
| [`memory_mechanisms.coverage.motor_memory`](src/memory_mechanisms/coverage/motor_memory.qvr.md) | The coverage table and the model audit for procedural and motor memory. |
| [`memory_mechanisms.coverage.prospective_memory`](src/memory_mechanisms/coverage/prospective_memory.qvr.md) | The coverage table and the model audit for prospective memory. |
| [`memory_mechanisms.survey`](src/memory_mechanisms/survey.qvr.md) | How the published models of the coverage tables were searched for, selected and counted. |

A project that needs only one module can import that module by its dotted name, since the root module re-exports `memory_mechanisms.association` alone.

The next table groups the main definitions of each module by what they compute. Each row is an operation or a small family of operations; a model of a particular experiment is assembled from several rows together with a task.

| Module | Main definitions | What they compute |
|---|---|---|
| [`memory_mechanisms.association`](src/memory_mechanisms/association.qvr.md) | `pool`, `bind`, `read`, `bind_binary`, `update_site` | sums of traces weighted by their match to a cue; association matrices; the binary attractor network of Hopfield (1982) |
| [`memory_mechanisms.traces`](src/memory_mechanisms/traces.qvr.md) | `echo`, `masked`, `base_level` | the MINERVA 2 echo; base-level activation $\log \sum_i t_i^{-d}$ in ACT-R |
| [`memory_mechanisms.context`](src/memory_mechanisms/context.qvr.md) | `drift`, `contexts`, `unit` | gradual change in temporal context, one input at a time or over a list |
| [`memory_mechanisms.interference`](src/memory_mechanisms/interference.qvr.md) | `encode`, `activation`, `choice_probabilities`, `gumbel_probabilities` | binding and interference in working memory |
| [`memory_mechanisms.motor`](src/memory_mechanisms/motor.qvr.md) | `expression`, `update`, `adapt` | motor adaptation with several rates of learning, one trial at a time or over a schedule |
| [`memory_mechanisms.choice`](src/memory_mechanisms/choice.qvr.md) | `rating`, `threshold_probability` | responses based on criteria and on noisy thresholds |

Each module gives the signature of every definition that it exports, and `qvr doc` followed by a module name prints them. The type checker establishes the shapes in each signature. The conditions on values (unit length, positive ages, positive scales) are the caller's to meet, and the defining module states them. The [package references](src/memory_mechanisms.qvr.md#package-references) list the published sources of the models.

Four further modules concern when one model of memory can replace another without changing any prediction, and they apply the conditions to published models.

- [Reductions between models](src/memory_mechanisms/reductions.qvr.md) states two conditions under which a replacement preserves the probability of every record, and it applies them to the models that the package implements.
- [Model coverage](src/memory_mechanisms/coverage.qvr.md) lists published models with the observations for which such a replacement holds, and the [model audit](src/memory_mechanisms/coverage.qvr.md#primary-model-audit) derives each entry. The [survey](src/memory_mechanisms/survey.qvr.md) describes how the models were selected.
- [Summaries of memory for retrieval](src/memory_mechanisms/summaries.qvr.md) derives summaries of fixed size for three retrieval models, including one of retrieval during parsing. The README of [`cognitive_interface`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/cognitive_interface/src/cognitive_interface/composition.qvr.md) states how a memory is combined with a parser and a task.

## Examples

The manifest lists one example.

- [Recall across sessions](src/memory_mechanisms/examples/fact_recall.qvr.md) computes the probability that a fact is recalled at the first test of a second session when the time between sessions is rescaled. It combines base-level activation with a noisy threshold. With effective ages 4 and 6, unit decay and noise, and a threshold of zero, the expected probability is $5/17$, and a very long interval with a large decay gives a probability of zero to within $10^{-14}$.

## Checks

At the workspace root, run `qvr ci source --member memory_mechanisms`. This stages the package's dependencies, builds it, and runs the tests of its literate modules and its example. In the package directory, `qvr lock` followed by `qvr test --no-cache src` runs the same tests against the local lockfile.

A passing run establishes that every module type-checks and that each test's stated value holds, exactly for the rational comparisons and to within $10^{-14}$ or $10^{-15}$ for the floating-point ones.

Three kinds of support should be kept apart. The type checker establishes that the dimensions of vectors and matrices agree at every call and that each exported operation has no effects. Each test checks one operation, or one composition of operations, at the parameters and inputs that it states. The reductions are arguments on paper: the package contains no `property` over generated inputs and no proof, and so a passing test supports a reduction only at the tested case.

Each expected value is small enough to check by hand from the published equation. Comparisons of rational values are exact, and those that involve outer products, matrix products, logarithms or square roots allow an error of $10^{-14}$, or $10^{-15}$ for the logistic threshold.

None of the tests fits a model to the responses of participants, and none reproduces a published fit or its predictions across experiments. `checks/test_reference_values.py` recomputes the expected values of the Gumbel, proportional, `unit`, `drift` and Hopfield tests from closed forms in 50-digit decimal arithmetic. The [coverage table](src/memory_mechanisms/coverage.qvr.md) marks which reductions have a test in QVR and which are derived only on paper.

The [model audit](src/memory_mechanisms/coverage.qvr.md#primary-model-audit) also gives numerical values for derivations that the package does not test, so that they can be compared with an independent implementation: for the rehearsal buffer of Atkinson and Shiffrin, the COIN model, Prospective Memory Decision Control, REM and SIMPLE.

## Versions

The manifest gives version 0.1.0 and requires Quivers 0.91 or later, installed with its `layers` extra. The workspace's `.github/qvr-ci.toml` configures publication under the handle `aaronstevenwhite.io`, and no release yet carries the package name `memory_mechanisms`, so depend on the package by path from a checkout until one does. The [changelog](CHANGELOG.md) gives the instructions for migrating from `human_memory`.

## License

The package is distributed under the MIT License. The [`LICENSE`](LICENSE) file gives the full text and names the copyright holder, Aaron Steven White. The package includes no separately licensed material.
