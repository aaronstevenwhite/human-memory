# Cognitive Interface

Understanding a sentence or a scene draws on several cognitive systems at once, such as a parser, a memory, and the visual system, and models of each are usually developed separately. To combine two such models, or to relate one to an experiment, each must state when information becomes available to it, so that its output at a time cannot depend on what happens later. `cognitive_interface` provides [QVR](https://quivers.dev/reference/qvr/) definitions for stating this and for running timed models in tasks that respond to them. It makes no assumptions about what a model represents.

The package is a [literate program](https://quivers.dev/reference/qvr/literate-modules/). Each module states its definitions mathematically and includes examples that `qvr test` checks.

## Getting started

Use Quivers >=0.91 with its `layers` extra. In a local project, set the `cognitive_interface` dependency to the path of this package before running `qvr lock`. Import `cognitive_interface` in a QVR module. The [first worked example](src/cognitive_interface/examples/active_perception.qvr.md) contains a runnable QVR test.

## Interface

| Module | Main definitions | What they do |
|---|---|---|
| [`cognitive_interface`](src/cognitive_interface.qvr.md) | `Clock`, `Event`, `prefix`, `Process`, `query`, `HistoryCut`, `Observe` | events with the times at which they occurred and became available, and a model evaluated on the information available at a time, $F(t, h\vert_t)$ |
| [`cognitive_interface.finite`](src/cognitive_interface/finite.qvr.md) | `Step`, `Protocol`, `Path`, `run` | the probability of every path, with its times, when a model with finitely many outcomes at each step interacts with a task |

### Add to a QVR project

Install Quivers with the `layers` extra using Python 3.14 or later, and run `qvr add` from the directory containing your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.91'
qvr add @aaronstevenwhite.io/cognitive_interface
```

It depends on [`interaction`](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/interaction/README.md), which computes the probabilities of a model's interaction with a task.

A model can define a history of events, samples, or continuous signals. `HistoryCut` states the equation for restricting a history more than once, and `Observe` uses that operation to run the same `Process` and `query` interface for each representation. The finite module handles models whose timed inputs and outputs are discrete events.

### Examples

The [example of active perception](src/cognitive_interface/examples/active_perception.qvr.md) reads reports that arrive late, integrates a continuous signal, and models a viewer whose eye movements determine when the next picture is seen.

[Composing cognitive models](README.md) states what a model must specify to be combined with others, and when one model can replace another. [Connecting a model](README.md) discusses how a grammar, a semantic theory, or a parser can be related to this interface. The [examples across packages](https://github.com/aaronstevenwhite/human-memory/blob/main/examples/README.md) of this workspace do so for minimalist and type-logical grammars, an incremental parser, and two theories of discourse, and they give the commands to run them.

### Run the tests

From this directory, run

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```

### Connecting a model

A model of memory in language processing is used together with a grammar, a semantic theory, or a parser, each of which is developed on its own terms. We call the code that connects such a theory to `cognitive_interface` an adapter. The interface states when information is available and how models are combined, and the theory states what counts as evidence and what follows from it.

### Operations

An account of memory in processing can be factored into operations, each with its own scientific commitments. A storage operation encodes or learns a representation from an event. An access operation maps a cue and the available state to retrieved evidence or to a failure. A transition uses that evidence together with the current grammatical state, a semantic operation interprets or updates a state, and an observation measures the result or the output of one of these operations.

Stored knowledge may consist of lexical entries, constructions, feature structures, or learned associations that affect access to them, and a deterministic lookup in a lexicon is a special case of access. Incremental processing may also retain partial derivations, unresolved dependencies, and predictions. The factorization places no boundary between long-term and short-term stores: a model with distinct stores can retrieve from one into the other, and a model with one store can implement the same operations over it. Which representations are stored, updated, and eligible together is part of the theory.

A sequential account often has four parts: a cue, which depends only on the available state and input; an access rule; a licensing operation, which can keep typed failures and unsatisfied requirements; and a transition or observation. If cue matching factors through fixed features and the updates of memory commute with the replacement, an association model can replace its list of traces by an additive summary, as [Reductions between models](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/docs/REDUCTIONS.md#cue-dependent-superposition) shows. That replacement is a claim to be checked for each model, and it leaves the cue, the licensing, and the use of the retrieved evidence as separate operations.

### Translating between representations

An adapter that translates a theory's own transitions into those of another model should state the condition under which the two agree. Let $K_N$ be the theory's joint law of the next state and the exported event, let $\pi$ translate states, $\rho$ exported events, and $\iota$ inputs, and let $K_C$ be the step of the other model. The condition is

$$
(\pi\times\rho)_* K_N(\cdot\mid s,e)
= K_C(\cdot\mid\pi(s),\iota(e))
$$

for every reachable state $s$ and permitted input $e$. With corresponding initial laws, a translation of events that preserves availability, and the same interventions by the task, induction then gives equal laws of the translated records. The states must include whatever affects the transition or the observation, such as partial derivations, the eligibility of hypotheses, unresolved requirements, errors, and unresolved outcomes.

Weaker claims need weaker conditions. For a semantic update, it suffices to relate the denotations or information states before and after the update. For a claim about a measurement alone, a common observation of the translated trace suffices, and the theory's own transitions remain the reference. A check of a readout on a completed proof establishes only that readout for that evidence.

### Grammars

The following representations can serve as stored entries, as views, or as processing states. Their types do not decide how memory is organized in time.

| Grammar | Knowledge that can be stored or accessed | Information carried through processing |
| --- | --- | --- |
| Shared representations (`grammar`) | `grammar.sign.Sign` for a category with a term, `grammar.features.Bundle` for flat features, `grammar.structures.Graph` and `grammar.sorts.Hierarchy` for typed feature structures, and rule schemas for constructions | located derivations, signs with spans, chart entries, or a view of the grammar's own state that keeps the relevant hypotheses |
| Combinatory categorial grammar (CCG) | lexical signs, `categorial.Category` templates, and rule schemas | chart spans and categories with their rule histories |
| Minimalist grammar (MG) | `mg.derivations.Entry` and `mg.chains.Stack` for lexical specifications, and stored constructions where a model posits them | expressions, active movers and their features, and outstanding licensing requirements |
| Type-logical grammar (TLG) | category templates, lexical meanings, and proof schemas | antecedents, sequents, and their outstanding hypotheses |

A model may use a shared view of the evidence, such as a sign, a chart, a located derivation, or a feature graph. `grammar.interpretation.Interpreter` maps the grammar's evidence to such a view or to the grammar's diagnostic, and a second interpreter can be applied if retrieving or using memory can also fail. A model may instead need the grammar's own evidence and operations. CCG and TLG can interpret their proofs as categorial signs, and MG takes an interpretation of its proof and checked expression from the caller. For other formalisms the evidence may be a derivation together with its derived tree, as in tree-adjoining grammar, or a feature graph with shared nodes, as in head-driven phrase structure grammar. If a model tests reentrancy, the view must record whether two paths lead to the same node, not only whether their labels are equal.

The view should be the smallest one that preserves the intended law. For a readout, equal views must give equal readouts under the same cue. For search or interpretation, they must also give the same observable and translated successor laws under the permitted interventions. For instance, a memory weight that favors derivations ending in Move can separate two candidates that have the same view as clauses, while the grammar's acceptance decisions stay the same.

An online model must take its candidates from what the grammar can expose at the current prefix, including open requirements and their resolution. `mg.memory.annotate` visits a completed proof, so it can measure a replay of a derivation, but the times in such a replay do not show that its evidence was available to an incremental parser. An incremental model can instead hold the partial MG expressions of a prefix in the state of a timed observer such as `parser_observers.timed` from Parser Linking.

### Semantics

An adapter can interpret a meaning supplied by a grammar, or it can read a semantic state directly. In the first case the grammar's interpreter runs first, followed by the domain's valuation, and in the second the context and its operations stay in the semantic formalism. An encoding can store the interpreted value or the evidence needed to interpret it later. The two agree only if the denotation is the same in the contexts of encoding and retrieval. A pronoun whose assignment changes between the two is a case in which they differ, and the theory then decides whether the adapter keeps the assignment or interprets the retrieved representation again in the current context.

Two theories can receive the same recalled content and still differ in their states. Two probabilistic common grounds, for instance, can agree on which worlds remain possible after the same proposition is recalled, but assign different conditional probabilities. Sharing the recalled content thus shows that memory is used in the same way at the probe, while the semantic theory determines the update and the value of the resulting state.

In probabilistic dynamic semantics, derivations are reweighted globally, and their evidence stays inside the semantic component. An adapter for it can retrieve the readings of a statement and then condition on them, so that the finite runner of `cognitive_interface.finite` normalizes only the branches of the response that follows.

### Where an adapter belongs

An adapter should be in the workspace of the theory or experiment whose assumptions it makes. `cognitive_interface` and `memory_mechanisms` thus need no dependency on any of those theories.

### Composing cognitive models

An experiment on language or perception engages several cognitive systems at once. A model of reading, for instance, may combine a parser, a memory from which the parser retrieves earlier phrases, and a task whose next stimulus depends on the reader's response. Each of these models has its own states and its own account of time, so to combine them we need to state what passes between them and when.

This document states what a model must specify to be combined with others, and the [`cognitive_interface`](README.md) package realizes these requirements for events in discrete time. We first state the condition that keeps a model from using information before it is available. We then describe how a memory is combined with a parser at a retrieval, and we give a condition under which one model can be replaced by another without changing any prediction. The last sections consider elapsed time and a model of vision.

### Causality

Let $I_{\le t}$ and $O_{\le t}$ be the spaces of input and output traces through time $t$, with restriction maps $r^I_{s,t}$ and $r^O_{s,t}$ for $s\le t$. A trace may consist of marked events, sampled arrays, continuous paths, or several of these on different ports. Write $F_t(\cdot\mid i)$ for the law of a model's outputs through $t$ given the input trace $i\in I_{\le t}$. The model is *causal* if the law of its outputs through $s$ depends only on the inputs through $s$,

$$
(r^O_{s,t})_* F_t(\cdot\mid i) = F_s(\cdot\mid r^I_{s,t}\, i).
\tag{1}
$$

The times in (1) are the times at which information becomes available to the model, which may be later than the times at which the corresponding events occur. An analysis of a whole trial can thus be an output, provided that it is emitted once all of its evidence has arrived.

Equation (1) does not by itself determine a law for models that affect one another at the same instant. A coupling must also say how such a circle is resolved, by a schedule, by a delay, or by joint dynamics that have a unique solution.

### A model as a transition

For a model that proceeds by events, let $U$ and $V$ be the spaces of incoming and outgoing events. A realization has a private state in $M$, an initial law, and a probability kernel

$$
K_M \colon M\times U\longrightarrow \mathcal P(M\times V).
\tag{2}
$$

At state $m$ and input $u$, the kernel gives a joint law of the next state $m'$ and the exported event $v$. The state can be the entire history, and a smaller state suffices if it retains what future interactions depend on. The types of events can distinguish encoding, retrieval, and the passage of time, with a silent event for a step in which the model changes its state and exports nothing. If a trial can end early, the end of the trial is one of the events.

### A memory combined with a parser

Suppose that a parser sends a request to a memory and waits for the reply. Let $p$ be the state of the parser, $x$ the available input, $p^*$ the state of the parser between request and reply, and $a$ an action that the task can observe. The joint step factors into three kernels,

$$
P_0(dp^*,du\mid p,x)\,
K_M(dm',dv\mid m,u)\,
P_1(dp',da\mid p^*,v).
\tag{3}
$$

The law of the composed step integrates out $p^*$, $u$, and $v$, except for events that the experiment records. The factorization is an assumption about cognition: given $m$ and $u$, the memory behaves in the same way whatever state of the parser gave rise to the request. If a fluctuating attentional state affects both operations, for instance, then (3) holds only once that state is included in $m$ or $u$.

The reply can affect the predictions in two ways, which differ in whether $P_1$ depends on $v$.

1. If $P_1$ does not depend on $v$, the analysis that the parser builds is unaffected by retrieval. The observation model can still use a statistic of the memory's law, such as its entropy or the surprisal of the phrase that the parser needed. The entropy is available at the time of the request, but the surprisal is available only once the parser has identified that phrase.
2. If $P_1$ depends on $v$, the retrieved item changes the parse. A failure to retrieve can lead to a repair, for instance, and the task can use $a$ to decide which input arrives next. The observation model then needs the law of the joint trajectories of the parser, the memory, and the task.

When several trajectories are possible, the likelihood of a record $y$ is a sum over the joint histories $h$ of the models, $p(y)=\sum_h p(h)\,p(y\mid h)$. This sum keeps the dependence between observations that share a history. A regression on a predictor averaged over histories is a different model with a likelihood of its own.

### When one model can replace another

Two models are interchangeable if they give the same law of exported events in composition with every parser and task that can use them. Any observation model defined on the exported events then gives the same law of the record. Agreement for one fixed sequence of stimuli establishes less, since it does not cover tasks that adapt to the responses.

A sufficient condition can be checked one step at a time. Let $\phi\colon M\to\overline M$ map the states of a model to those of a proposed replacement. The condition is that

$$
(\phi\times\mathrm{id}_V)_* K_M(\cdot\mid m,u)
=K_{\overline M}(\cdot\mid\phi(m),u)
\tag{4}
$$

for every reachable state $m$ and permitted input $u$. In finite spaces, the left side adds the probabilities of all transitions that have the same exported event and the same image of the next state. If the replacement starts from the image of the initial law, then after each event the two compositions assign the same law to the image of the state and the history of exported events. The parser and the task choose their next steps from that history alone, so the equality holds for every finite trace by induction.

Equality of the retrieval probabilities at each probe is weaker than (4). Suppose that two models each return one of two items with equal probability at a first probe and at a second, but that one model repeats its first response and the other reverses it. The probabilities at each probe are the same, though the records of trials that continue only after a particular first response differ. Condition (4) excludes this case because it concerns the joint law of the event and the next state.

The same map of states can also satisfy (4) for one type of event and not for another. Let the state be a pair of strengths $(a,b)$ with $a,b>0$, let a probe leave it unchanged, and let $\phi(a,b)=a+b$. If the probe exports the total strength, (4) holds. If it exports an item sampled in proportion to its strength, then exchanging unequal $a$ and $b$ changes the probability of the first item but not the sum, so (4) fails.

The [reductions for retrieval models](https://github.com/aaronstevenwhite/human-memory/blob/main/packages/memory_mechanisms/docs/SHARED_STRUCTURE.md) apply (4) to models in `memory_mechanisms`. [Connecting a model](README.md#translating-between-representations) gives the form of the condition that also translates inputs and events from one theory's terms to another's.

### Elapsed time

If a retrieval takes time, the exported event carries the time at which it resolves, and the choice of item and the time are drawn jointly. Other input may arrive in the meantime, so the state must hold the requests that are still pending, and the composition must order arrivals and resolutions. For two such models to be interchangeable, (4) must hold for the times as well as the items.

The [`cognitive_interface.finite`](src/cognitive_interface/finite.qvr.md) module runs models with finitely many outcomes at each step and gives each outcome a weight and a time. The `parser_observers.timed` module of [Parser Linking](https://github.com/aaronstevenwhite/parser-linking) provides a queue of timers and routes the parser's actions to the task, with a single successor at each step.

### A model of vision

Nothing above is specific to memory. A model of vision might receive images and export a distribution over locations and features that changes with time. A controller could convert that distribution to eye movements, which change the next image, and a memory could retain a representation of an object or return a prior over its location. The models may retain different information and run at different rates.

The coupling then states what counts as an encoding event for the memory, whether a retrieved item can shift attention, and which observations are available before the next action. These choices belong to the theory of vision or to the experiment. For this reason `cognitive_interface` has no types for probes, traces, or retrieval, and it does not depend on `memory_mechanisms`.

## Examples

- [An example of active perception](src/cognitive_interface/examples/active_perception.qvr.md) Late reports and a continuous signal queried by availability, and a viewer whose gaze decides when the next picture appears.

## Checks

Run `qvr ci source --member cognitive_interface` at the workspace root to stage dependencies and check this package. With a lockfile in this package, `qvr test --no-cache src` runs the literate checks.

## Versions

The manifest identifies version 0.1.0. See the [changelog](CHANGELOG.md) for changes and migration notes.

## License

[Package license](LICENSE).
