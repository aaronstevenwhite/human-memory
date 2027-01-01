---
title: "The probability of a record of a model in a task"
description: "The probability of a record as a signature, with a model and a task as weighted relations whose join gives it for finite sessions, and programs whose weight gives it for continuous and timed models."
---

In many experiments the next input depends on what the participant just did. For instance, a person may be prompted for further words until they say that they can recall no more, or a picture may appear only once the eyes have reached a certain place. The probability of the resulting record then depends jointly on the model of the participant and on the task, and so neither can be evaluated alone.

This package takes a separate description of each and computes the probability of a record exactly. This module declares the signature `Recorded` of such a computation and gives its two kinds of instance: the join of two relations for a finite model and its task, and a program for a model with continuous or timed states. It also declares `Obligation`, which checks the one condition that the join requires of a task, and it states sequential composition and interruption, the two operations that combine the laws of single steps, as programs. [`interaction.runs`](interaction/runs.qvr.md) runs a finite model through an adaptive task.

## Models

Let a model have states $s$, and let it respond to an input $i$ with a response $a$. One step gives the joint weight of the response and the next state,

$$K(s', a \mid s, i).$$

The two are given jointly because they are usually dependent, as when recalling a word changes what is recalled next. With finitely many states and inputs, the next-state probabilities that $K$ determines are those of a probabilistic automaton in the sense of [Rabin (1963, Section II, Definition 4, p. 234)](https://doi.org/10.1016/S0019-9958%2863%2990290-0), to which $K$ adds a response at each step.

Whatever the model, an experiment needs the probability of a record from it. `Recorded` is the [signature](https://quivers.dev/reference/qvr/signatures-and-functors/) of that operation: a family `Record` of records and a computation `probability` that takes a record to a real number and has the empty effect row `!{}`. The type checker establishes these types for every instance. That the number is a probability, and that a record the model cannot produce has probability zero, is an obligation of each instance that the signature does not state.

`Mass(R)` exports `total`, which sums the probabilities of a list of records by a left fold from zero. The sum is the probability of any condition on a record whose records can be listed, such as the condition that the task was still running when the record ended. The fold does not remove duplicates, and so the list must hold each record once.

There are two kinds of instance, because a model with finitely many states and a model with continuous or timed states are different objects.

1. A model with finitely many states, inputs, and responses is a weighted [relation](https://quivers.dev/reference/qvr/relation-declarations.qvr/) from words of inputs to words of responses in the [Markov algebra](https://quivers.dev/reference/qvr/relation-declarations.qvr/#weights), whose weights are probabilities. Each arc reads an input, writes a response, and moves the state, with the weight $K(s', a \mid s, i)$. A task is a relation in the other direction, from responses to the inputs that it offers next, so that the next input can depend on every earlier response.

   `Session` is the signature of a model with its task, and `Run(P)` joins the two on their shared tape of inputs. Its `probability` reads a record of responses on the response tape of each relation and leaves the input tape unobserved. The input word is thus summed over, as are the paths of states, and the weight of a record of responses is the probability that the model, run through the task, produces it,

   $$P(a_1 \ldots a_n) = \sum_{i_1 \ldots i_n} \prod_k K(s_{k+1}, a_k \mid s_k, i_k)\, T(i_k \mid a_1 \ldots a_{k-1}),$$

   with $T$ the choice of the task. A record of `Run(P)` is a string of response symbols separated by spaces, and one that no path of the join spells has weight exactly zero. A record with a symbol outside the `Response` alphabet is an error, which `probability` reports when it runs. `probability` evaluates the join under the default [limits](https://quivers.dev/reference/qvr/generated-computations/) of `std.strings`, which bound the states built and the arcs examined in one call, and it refuses a record that exceeds them.
2. A model whose state is continuous, such as a matrix of traces or the states of motor processes, or whose inputs arrive at real times, is a [program](https://quivers.dev/reference/qvr/probabilistic-programs/). Its discrete responses are drawn with `marginalize` where they are summed out and observed where a record gives them, and its continuous state is carried by a scan. The probability of a record is the program's weight, and the model's module implements `Recorded` with it.

`Session` declares two alphabets, `Input` and `Response`, and two relations in the Markov algebra: `answer`, from inputs to responses, and `task`, from responses to inputs. It specifies the two relations without live weights, and `Run(P)` accordingly evaluates their join with an empty record of weights. A model with free parameters is a functor over a module that holds them, and its arcs name that module's members as their weights, so that each parameter module gives one session.

The model and the task are given in one signature, since two signatures cannot share an alphabet, and the join requires the model's input tape and the task's output tape to be one alphabet. A task thus cannot be written once and joined with several models, and each session declares its own.

Every instance of `Session` owes one obligation: the task's weight for an input may depend on the responses before it but not on the response to that input. The join does not enforce the obligation. It relates whole words of responses and inputs, and so it accepts a task that offers an input on reading the response to it. The records of such a task have probabilities that sum to more than one.

`Obligation(P)` checks the obligation from the task alone. Let $p x$ and $p y$ be two words of responses that differ only in the last response, and let $w$ be a word of inputs of the same length. `offered` gives the task's weight for offering $w$ while reading a word of responses, and `total` gives that weight summed over every $w$. A task keeps the obligation when it offers $w$ with the same conditional probability after either word,

$$\mathrm{offered}(p x, w)\, \mathrm{total}(p y) = \mathrm{offered}(p y, w)\, \mathrm{total}(p x),$$

for every such pair and every $w$. `gap` is the absolute difference of the two sides at one pair and one $w$.

The following block declares the two signatures, `Mass(R)`, `Run(P)`, and `Obligation(P)`. `Run(P)` is ascribed `Recorded` with `Record = String`, and so the type checker establishes that every session gives a `probability` of the declared type. The tests of [`interaction.runs`](interaction/runs.qvr.md#examples) check its values for one task at two rates of success, and the [package checks](../checks/test_refusals.py) require its two errors.

```qvr
import std.data as D
import std.strings as S
import std.weights as Weights

#! The probability of a record of a model in a task.
export signature Recorded
    family Record : Type
    define probability(record : Record) : Real !{}

#! The total probability of a list of records.
export module Mass(R : Recorded)
    export define total(records : D.List[R.Record]) : Real !{} =
        D.fold_left[R.Record, Real](add, 0.0, records)
    where
        define add(sum : Real, record : R.Record) : Real !{} =
            let p <- R.probability(record)
            return sum + p

#! A model and a task over shared alphabets of inputs and responses.
#! Every instance owes one obligation: the task's weight for an input may
#! depend on the responses before it but not on the response to that input,
#! so that the join gives
#! sum over i of prod K(s', a_k | s_k, i_k) T(i_k | a_1 ... a_{k-1}). The join
#! relates whole words of responses and inputs, so it accepts a task that
#! offers an input on reading the response to it, and the records of such a
#! task have probabilities that sum to more than one. `Obligation(P)` checks
#! the obligation from the task alone.
export signature Session
    alphabet Input
    alphabet Response
    relation answer [algebra=markov]
        input Input
        output Response
    relation task [algebra=markov]
        input Response
        output Input

#! The model run through the task: the join on the inputs and the responses.
export module Run(P : Session) : Recorded
    export family Record : Type = String

    export relation run = join(P.answer, P.task, 0, 1, keep_shared=true)

    #! The probability of a record, a string of response symbols.
    export define probability(record : String) : Real !{} =
        let lim <- S.limits()
        run.weight(run.any0, run.tape1_split(record), run.tape2_split(record), {}, lim)

#! The obligation of a session's task, read from the task alone. Let p x
#! and p y be two words of responses that differ only in the last, w a word
#! of inputs of the same length, weight(p x, w) the task's weight for
#! offering w while reading p x, and total(p x) that weight summed over
#! every w. A task keeps the obligation when it offers w with the same
#! conditional probability after either word,
#! weight(p x, w) total(p y) = weight(p y, w) total(p x),
#! for every such pair and every w. `gap` is the difference of the two
#! sides at one pair and one w.
export module Obligation(P : Session)
    #! The task's weight for offering a word of inputs while reading a word of responses.
    export define offered(read : String, offer : String) : Real !{} =
        let lim <- S.limits()
        P.task.weight(P.task.tape0_split(read), P.task.tape1_split(offer), {}, lim)

    #! The task's weight for a word of responses, summed over the words it offers.
    export define total(read : String) : Real !{} =
        let lim <- S.limits()
        P.task.weight(P.task.tape0_split(read), P.task.any1, {}, lim)

    #! The failure of the obligation at two words of responses that differ
    #! only in the last, for one offered word.
    export define gap(first : String, second : String, offer : String) : Real !{} =
        let a <- offered(first, offer)
        let b <- offered(second, offer)
        let ta <- total(first)
        let tb <- total(second)
        return abs(a * tb - b * ta)
```

## Operations on a step

Two operations combine the laws of single steps. Sequential composition follows a law $K$ by a law $L$ that depends on the outcome of the first,

$$(K \mathbin{;} L)(u, b) = \sum_{s, a} K(s, a)\, L(u, b \mid s, a),$$

and an interruption gives one outcome $(s_0, a_0)$ the probability $q$ and a law $K$ the rest,

$$K'(s', a) = q\, \mathbf{1}[(s', a) = (s_0, a_0)] + (1 - q)\, K(s', a).$$

Both are marginalizations. In a program, `marginalize` draws the first outcome, conditions what follows on it, and sums it out. Sequential composition is thus a `marginalize` block around the second law, and an interruption is a `marginalize` block over a gate that interrupts with probability $q$.

The programs below apply `normalize` to weights that do not sum to one before they draw from them, so that the two laws of a sequential composition are normalized separately. When it runs, a program refuses a law with a negative or nonfinite weight or a total other than one. An interruption whose $q$ lies outside $[0, 1]$ is refused on this ground, since one of the gate's two weights, $1 - q$ and $q$, is then negative.

A program draws over declared finite objects, and it cannot draw over the alphabet of a signature parameter. The package thus exports neither operation as a definition over the outcomes of an arbitrary model. Each model writes the two blocks for its own outcomes, as the examples below do for theirs.

## Examples

The tests state both operations as programs over fixed outcomes and check them. Neither `sequential` nor `interrupted` is exported, since each is fixed at its own outcomes.

In `sequential`, the first stage is quick with weight 1 and slow with weight 3, and success then has weight 1 against a failure weight of 1 after a quick stage and of 3 after a slow one. Success thus has probability $\frac14 \cdot \frac12 + \frac34 \cdot \frac14 = \frac{5}{16}$, in which each factor is a weight divided by the total of its own law.

In `interrupted`, the fallback has two outcomes with weights 1 and 2. With $q = 1/4$ the interruption gives the three outcomes the probabilities $1/4$, $1/4$, and $1/2$. With $q = 1$ the interrupting outcome is certain, and with $q = 0$ it is impossible.

`std.weights.weigh` is the [handler](https://quivers.dev/reference/qvr/effects-and-handlers/) that returns a program's log weight with its value, and the definitions below exponentiate that weight. The tests of the two operations run in float64 and compare each probability with its closed form to within $10^{-15}$, except the impossible outcome at $q = 0$, which must be exactly zero.

The [package checks](../checks/test_refusals.py) run the two programs from Python. They require the interruption to be refused at $q = 1.5$ and at $q = -0.5$, where a gate weight is negative, and to run at $q = 1/4$. They also require the refusal of a gate with an infinite weight and of a gate whose weights total zero, which the fixture module `interaction_refusals` states.

The remaining tests concern the obligation of a session. Three sessions share one model, which answers `left` with `x` and `right` with `y`. `Offering` offers `left` whatever the response, and its two records of one response have total probability one. `Peeking` offers `left` on reading `x` and `right` on reading `y`, so that it reads the response to its own offer, and its two records of one response have total probability two.

`Obligation` separates the two tasks. Its gap is 1 for `Peeking` at either offered input, and it is 0 for `Offering` at words of one and of two responses. `Halving` offers `left` after either response but weighs the response `y` by one half. Its totals after the two responses are thus 1 and $1/2$, and its gap is still 0, since the offer has the same conditional probability after each response. These tests compare each gap and each total exactly.

```qvr
object Trial : FinSet 1
object Position : Int
object Gate : FinSet 2
object Speed : FinSet 2

# The first stage is quick (1) with weight 1 and slow (0) with weight 3.
# Success (1) then has weight 1 against a failure (0) weight of 1 after a
# quick stage and of 3 after a slow one.
program sequential(succeeded : Fin 2) : Trial -> Position
    let succeeded_position = int(succeeded)
    let first = [3.0, 1.0]
    marginalize quick : Speed <- Categorical(probs=normalize(first))
        let quick_position = int(quick)
        let second = select(quick_position == 1, [1.0, 1.0], [3.0, 1.0])
        observe succeeded <- Categorical(probs=normalize(second))
    return succeeded_position

# An interruption with probability q yields outcome 0, and otherwise the
# fallback law over outcomes 1 and 2, with weights 1 and 2.
program interrupted(q : Real, outcome : Fin 3) : Trial -> Position
    let outcome_position = int(outcome)
    let gate = [1.0 - q, q]
    let fallback = normalize([0.0, 1.0, 2.0])
    let interruption = [1.0, 0.0, 0.0]
    marginalize stopped : Gate <- Categorical(probs=gate)
        let stopped_position = int(stopped)
        let law = select(stopped_position == 1, interruption, fallback)
        observe outcome <- Categorical(probs=law)
    return outcome_position

define weigh_sequential(succeeded : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        sequential(from_int[Fin 2](succeeded))

define weigh_interrupted(q : Real, outcome : Int) : Int * LogWeight !{} =
    handle score with Weights.weigh[Int] in
        interrupted(q, from_int[Fin 3](outcome))

define sequential_success() : Real !{} =
    let run <- weigh_sequential(1)
    return exp(weight_value(run[1]))

define interruption(q : Real, outcome : Int) : Real !{} =
    let run <- weigh_interrupted(q, outcome)
    return exp(weight_value(run[1]))

test "sequential laws are normalized separately" [numbers=float64] =
    expect sequential_success() == 0.3125 within 1e-15

test "an interruption takes q and the fallback law the rest" [numbers=float64] =
    expect interruption(0.25, 0) == 0.25 within 1e-15
    expect interruption(0.25, 1) == 0.25 within 1e-15
    expect interruption(0.25, 2) == 0.5 within 1e-15
    expect interruption(1.0, 0) == 1.0 within 1e-15
    expect interruption(0.0, 0) == 0.0 within 0

# A model that answers `left` with x and `right` with y, under a task that
# offers `left` on reading x and `right` on reading y: the task reads the
# response to the input that it offers, which breaks the obligation of
# `Session`. The join accepts it.
module Peeking : Session
    export object Input : {left, right}
    export object Response : {x, y}

    export relation answer [algebra=markov]
        input Input
        output Response
        state ready
        initial ready [weight=1.0]
        arc ready -> ready [labels=(left, x), weight=1.0]
        arc ready -> ready [labels=(right, y), weight=1.0]
        final ready [weight=1.0]

    export relation task [algebra=markov]
        input Response
        output Input
        state open
        initial open [weight=1.0]
        arc open -> open [labels=(x, left), weight=1.0]
        arc open -> open [labels=(y, right), weight=1.0]
        final open [weight=1.0]

# The same model under a task that offers `left` whatever the response.
module Offering : Session
    export object Input : {left, right}
    export object Response : {x, y}

    export relation answer [algebra=markov]
        input Input
        output Response
        state ready
        initial ready [weight=1.0]
        arc ready -> ready [labels=(left, x), weight=1.0]
        arc ready -> ready [labels=(right, y), weight=1.0]
        final ready [weight=1.0]

    export relation task [algebra=markov]
        input Response
        output Input
        state open
        initial open [weight=1.0]
        arc open -> open [labels=(x, left), weight=1.0]
        arc open -> open [labels=(y, left), weight=1.0]
        final open [weight=1.0]

module PeekingRuns = Run(Peeking)
module OfferingRuns = Run(Offering)

# The two records of one response have total probability one under the task
# that keeps the obligation, and two under the task that breaks it.
test "a task that reads the response to its own offer breaks the run formula" [numbers=float64] =
    expect OfferingRuns.probability("x") == 1.0 within 1e-15
    expect OfferingRuns.probability("y") == 0.0 within 0
    expect PeekingRuns.probability("x") == 1.0 within 1e-15
    expect PeekingRuns.probability("y") == 1.0 within 1e-15

# A task that offers `left` after either response but weighs the response
# `y` by one half: its totals differ between the two responses, and the
# offer has the same conditional probability after each.
module Halving : Session
    export object Input : {left, right}
    export object Response : {x, y}

    export relation answer [algebra=markov]
        input Input
        output Response
        state ready
        initial ready [weight=1.0]
        arc ready -> ready [labels=(left, x), weight=1.0]
        arc ready -> ready [labels=(right, y), weight=1.0]
        final ready [weight=1.0]

    export relation task [algebra=markov]
        input Response
        output Input
        state open
        initial open [weight=1.0]
        arc open -> open [labels=(x, left), weight=1.0]
        arc open -> open [labels=(y, left), weight=0.5]
        final open [weight=1.0]

module PeekingObligation = Obligation(Peeking)
module OfferingObligation = Obligation(Offering)
module HalvingObligation = Obligation(Halving)

test "the obligation fails for the task that reads the response to its offer" [numbers=float64] =
    expect PeekingObligation.gap("x", "y", "left") == 1.0 within 0
    expect PeekingObligation.gap("x", "y", "right") == 1.0 within 0
    expect OfferingObligation.gap("x", "y", "left") == 0.0 within 0
    expect OfferingObligation.gap("x", "y", "right") == 0.0 within 0
    expect OfferingObligation.gap("x x", "x y", "left left") == 0.0 within 0
    expect OfferingObligation.gap("y x", "y y", "left left") == 0.0 within 0

test "a task whose totals differ between two responses keeps the obligation when it offers the same word after each" [numbers=float64] =
    expect HalvingObligation.total("x") == 1.0 within 0
    expect HalvingObligation.total("y") == 0.5 within 0
    expect HalvingObligation.gap("x", "y", "left") == 0.0 within 0
    expect HalvingObligation.gap("x", "y", "right") == 0.0 within 0
```

## References

- Rabin, M. O. (1963). Probabilistic automata. *Information and Control*, 6(3), 230–245. [doi:10.1016/S0019-9958(63)90290-0](https://doi.org/10.1016/S0019-9958%2863%2990290-0)
