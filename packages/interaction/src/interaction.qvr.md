---
title: "Weighted steps of a model"
description: "The probability of a record as a signature, with a model and a task as weighted relations whose join gives it for finite sessions, and programs whose weight gives it for continuous and timed models."
---

In many experiments the next input depends on what the participant just did. A person may be prompted for further words until they say that they can recall no more, or a picture may appear only once the eyes have reached a certain place. The probability of the resulting record then depends jointly on the model of the participant and on the task, and so neither can be evaluated alone.

This package takes a separate description of each and computes the probability of a record exactly. This module states what such a computation provides and gives its two kinds of instance, and [`interaction.runs`](interaction/runs.qvr.md) runs a model through an adaptive task.

## Models

Let a model have states $s$, and let it respond to an input $i$ with a response $a$. One step gives the joint weight of the response and the next state,

$$K(s', a \mid s, i).$$

The two are given jointly because they are usually dependent, as when recalling a word changes what is recalled next. With finitely many states and inputs, the next-state probabilities that $K$ determines are those of a probabilistic automaton in the sense of [Rabin (1963)](https://doi.org/10.1016/S0019-9958(63)90290-0), to which $K$ adds a response at each step.

Whatever the model, what an experiment needs from it is the probability of a record. `Recorded` is the signature of that operation: a family `Record` of records and their `probability`. A record that the model cannot produce has probability zero. `Mass(R)` sums the probabilities of a list of records, which gives the probability of any condition on a record whose records can be listed, such as the condition that the task was still running when the record ended.

There are two kinds of instance, because a model with finitely many states and a model with continuous or timed states are different objects.

1. A model with finitely many states, inputs and responses is a weighted relation from words of inputs to words of responses in the Markov algebra: each arc reads an input, writes a response and moves the state, with the weight $K(s', a \mid s, i)$. A task is a relation in the other direction, from responses to the inputs that it offers next, so that the next input can depend on every earlier response. `Session` is the signature of a model with its task, and `Run(P)` joins the two on their shared tapes. The input word is summed over, and the weight of a record of responses is the probability that the model, run through the task, produces it,

   $$P(a_1 \ldots a_n) = \sum_{i_1 \ldots i_n} \prod_k K(s_{k+1}, a_k \mid s_k, i_k)\, T(i_k \mid a_1 \ldots a_{k-1}),$$

   with $T$ the choice of the task. A record of `Run(P)` is a string of response symbols, and one that no path of the join spells has weight exactly zero.
2. A model whose state is continuous, such as a matrix of traces or the states of motor processes, or whose inputs arrive at real times, is a program. Its discrete responses are drawn with `marginalize` where they are summed out and observed where a record gives them, and its continuous state is carried by a scan. The probability of a record is the program's weight, and the model's module implements `Recorded` with it.

The signature `Session` specifies its two relations without live weights, so an instance holds its model's numbers as constants in its arcs. A signature cannot yet leave a relation's weights record abstract, and an instance cannot read its arc weights from a parameter module, so a model with free parameters is stated once for each value of its parameters. The model and the task are given in one signature, since two signatures cannot yet share an alphabet, and the join requires the model's input tape and the task's output tape to be one alphabet.

```qvr
import std.data as D
import std.strings as S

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
```

## Operations on a step

Two operations combine the laws of single steps. Sequential composition follows a law $K$ by a law $L$ that depends on the outcome of the first,

$$(K \mathbin{;} L)(u, b) = \sum_{s, a} K(s, a)\, L(u, b \mid s, a),$$

and an interruption gives one outcome $(s_0, a_0)$ the probability $q$ and a law $K$ the rest,

$$K'(s', a) = q\, \mathbf{1}[(s', a) = (s_0, a_0)] + (1 - q)\, K(s', a).$$

Both are marginalizations. In a program, `marginalize` draws the first outcome, conditions what follows on it, and sums it out, so sequential composition is a `marginalize` block around the second law, and an interruption is a `marginalize` block over a gate that is open with probability $q$. A program normalizes each law it draws from, so the two laws of a sequential composition are normalized separately, and it refuses a law with a negative or nonfinite weight or a total of zero when it runs. A program draws over declared finite objects, so these compositions are written for the outcomes of each model, as the examples below do, since a program cannot yet draw over the alphabet of a signature parameter.

## Examples

The tests state both operations as programs and check them. If the first stage is quick with weight 1 and slow with weight 3, and success then has weight 1 against a failure weight of 1 after a quick stage and of 3 after a slow one, success has probability $\frac14 \cdot \frac12 + \frac34 \cdot \frac14 = \frac{5}{16}$. With $q = 1/4$ and a fallback of two outcomes with weights 1 and 2, the interruption gives the probabilities $1/4$, $1/4$ and $1/2$; with $q = 1$ the interrupting outcome is certain, and with $q = 0$ it is impossible. `weigh` is the handler that returns a program's log weight with its value. The [package checks](../checks/test_refusals.py) confirm that a program refuses a law with a negative weight or a total of zero.

```qvr
object Trial : FinSet 1
object Gate : FinSet 2
object Speed : FinSet 2

#! The value of a program with its total log weight.
export handler weigh[A : Type] for Score : A -> A * Real with (total : Real) [coverage=total, forwards=none, implementation=authored]
    return x =>
        return (x, total)
    add(w : LogWeight) resumes 1 =>
        resume() with (total + weight_value(w))

# The first stage is quick (1) with weight 1 and slow (0) with weight 3.
# Success (1) then has weight 1 against a failure (0) weight of 1 after a
# quick stage and of 3 after a slow one.
program sequential(succeeded : Int) : Trial -> Trial
    let first = [3.0, 1.0]
    marginalize quick : Speed <- Categorical(probs=first)
        let second = select(quick == 1, [1.0, 1.0], [3.0, 1.0])
        observe succeeded <- Categorical(probs=second)
    return succeeded

# An interruption with probability q yields outcome 0, and otherwise the
# fallback law over outcomes 1 and 2, with weights 1 and 2.
program interrupted(q : Real, outcome : Int) : Trial -> Trial
    let gate = [1.0 - q, q]
    let fallback = [0.0, 1.0, 2.0]
    let interruption = [1.0, 0.0, 0.0]
    marginalize stopped : Gate <- Categorical(probs=gate)
        let law = select(stopped == 1, interruption, fallback)
        observe outcome <- Categorical(probs=law)
    return outcome

define weigh_sequential(succeeded : Int) : Int * Real !{} =
    handle score with weigh[Int](0.0) in
        sequential(succeeded)

define weigh_interrupted(q : Real, outcome : Int) : Int * Real !{} =
    handle score with weigh[Int](0.0) in
        interrupted(q, outcome)

define sequential_success() : Real !{} =
    let run <- weigh_sequential(1)
    return exp(run[1])

define interruption(q : Real, outcome : Int) : Real !{} =
    let run <- weigh_interrupted(q, outcome)
    return exp(run[1])

test "sequential laws are normalized separately" [numbers=float64] =
    expect sequential_success() == 0.3125 within 1e-15

test "an interruption takes q and the fallback law the rest" [numbers=float64] =
    expect interruption(0.25, 0) == 0.25 within 1e-15
    expect interruption(0.25, 1) == 0.25 within 1e-15
    expect interruption(0.25, 2) == 0.5 within 1e-15
    expect interruption(1.0, 0) == 1.0 within 1e-15
    expect interruption(0.0, 0) == 0.0 within 0
```

## References

- Rabin, M. O. (1963). Probabilistic automata. *Information and Control*, 6(3), 230–245. [doi:10.1016/S0019-9958(63)90290-0](https://doi.org/10.1016/S0019-9958(63)90290-0)
