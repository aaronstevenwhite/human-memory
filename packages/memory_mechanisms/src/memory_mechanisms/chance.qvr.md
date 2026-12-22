---
title: "Chance and exact laws"
description: "A finite chance effect whose handlers return the exact expectation of a drawing model by resuming each outcome of positive probability, and a handler that totals the log weight of a program's observations."
---

```qvr
# The effect states draws whose laws depend on the outcomes of earlier draws,
# as in the eviction of a rehearsal buffer or the seating of a restaurant
# franchise. As a program, such a chain is a nest of `marginalize` blocks,
# which the Quivers release this workspace pins refuses at run time; the
# effect is the form of the chain that runs, and a property below checks it
# against a program with one latent.
export effect Chance
    flip : Real -> Bool

export instance chance : Chance

# A flip resumes only the outcomes of positive probability, so that a branch
# of probability zero is never evaluated. A probability outside [0, 1], or
# one that is not finite, is refused by `positive_parameter`.
export handler expectation for Chance : Real -> Real [coverage=total, forwards=none, implementation=authored]
    return value =>
        return value
    flip(p : Real) resumes omega =>
        if p == 1.0 then
            resume(true)
        else
            if p == 0.0 then
                resume(false)
            else
                let heads = positive_parameter(p)
                let tails = positive_parameter(1.0 - p)
                let yes <- resume(true)
                let no <- resume(false)
                return heads * yes + tails * no

export handler expectations[m : Nat] for Chance : Real[Fin m] -> Real[Fin m] [coverage=total, forwards=none, implementation=authored]
    return value =>
        return value
    flip(p : Real) resumes omega =>
        if p == 1.0 then
            resume(true)
        else
            if p == 0.0 then
                resume(false)
            else
                let heads = positive_parameter(p)
                let tails = positive_parameter(1.0 - p)
                let yes <- resume(true)
                let no <- resume(false)
                return heads * yes + tails * no

# Weights normalized to a law. `positive_parameter` raises an error on a
# total that is not finite and positive, and on the indicator of a negative
# entry.
export define law[n : Nat](weights : Real[Fin n]) : Real[Fin n] !{} =
    let total = positive_parameter(sum(weights))
    let nonnegative = positive_parameter(select(min(weights) >= 0.0, 1.0, 0.0))
    return nonnegative * weights / total

# A draw of an index from nonnegative weights. The entries are considered
# in order from entry 0. An entry before the last entry of positive weight is
# taken with its probability given that no earlier entry was, by a flip, and
# otherwise the next entry is considered; an entry of weight zero is passed
# over without a flip, and the last entry of positive weight is taken when it
# is reached. The draw recurs on the entry considered, since a handler of the
# effect is discharged over calls and branches but not over a fold.
export define choose[n : Nat](weights : Real[Fin n]) : Int !{chance} =
    let p <- law[n](weights)
    let last = max(for q : Fin n. select(p[q] > 0.0, q, 0))
    let after = for q : Fin n. sum over j : Fin n. select(j > q, p[j], 0.0)
    considered[n](p, after, 0, last)

define considered[n : Nat](p : Real[Fin n], after : Real[Fin n], q : Int, last : Int) : Int !{chance} =
    if q >= last then
        return last
    else
        if p[q] == 0.0 then
            considered[n](p, after, q + 1, last)
        else
            let take <- perform chance.flip(p[q] / (p[q] + after[q]))
            if take then
                return q
            else
                considered[n](p, after, q + 1, last)

export handler weigh[A : Type] for Score : A -> A * Real with (total : Real) [coverage=total, forwards=none, implementation=authored]
    return value =>
        return (value, total)
    add(w : LogWeight) resumes 1 =>
        resume() with (total + weight_value(w))
```

## Examples

```qvr
define indicator(event : Bool) : Real !{} =
    return select(event, 1.0, 0.0)

define both_heads() : Real !{chance} =
    let first <- perform chance.flip(0.25)
    let second <- perform chance.flip(0.5)
    indicator(first && second)

define both_heads_probability() : Real !{} =
    handle chance with expectation in
        both_heads()

# A flip chooses the weights of a later draw.
define dependent_draw(target : Int) : Real !{chance} =
    let row <- perform chance.flip(0.5)
    let weights = select(row, [2.0, 1.0, 1.0], [0.0, 0.0, 1.0])
    let column <- choose[3](weights)
    indicator(column == target)

define dependent_probability(target : Int) : Real !{} =
    handle chance with expectation in
        dependent_draw(target)

define count_of_heads() : Real !{chance} =
    let first <- perform chance.flip(0.75)
    let second <- perform chance.flip(0.75)
    return select(first, 1.0, 0.0) + select(second, 1.0, 0.0)

define mean_heads() : Real !{} =
    handle chance with expectation in
        count_of_heads()

test "independent flips multiply" [numbers=float64] =
    expect both_heads_probability() == 0.125 within 1e-12

test "a draw weighs each outcome by its normalized weight under the flip that chose the weights" [numbers=float64] =
    expect dependent_probability(0) == 0.25 within 1e-12
    expect dependent_probability(1) == 0.125 within 1e-12
    expect dependent_probability(2) == 0.625 within 1e-12

test "the expectation of a count is the sum of the outcome probabilities" [numbers=float64] =
    expect mean_heads() == 1.5 within 1e-12

# A branch that a flip of probability one never takes is never evaluated,
# and so a value it would divide by zero to compute does not reach the
# expectation.
define certain(divisor : Real) : Real !{chance} =
    let heads <- perform chance.flip(1.0)
    if heads then
        return 1.0
    else
        return 1.0 / divisor

define certain_value() : Real !{} =
    handle chance with expectation in
        certain(0.0)

test "a flip resumes only outcomes of positive probability" =
    expect certain_value() == 1 exactly

# The same dependent draw as a program: one latent for the flip, and the
# drawn column observed.
object Trial : FinSet 1
object Coin : FinSet 2

program dependent(target : Int) : Trial -> Trial
    let rows = [0.5, 0.5]
    marginalize row : Coin <- Categorical(probs=rows)
        let weights = select(row == 1, [0.5, 0.25, 0.25], [0.0, 0.0, 1.0])
        observe target <- Categorical(probs=weights)
    return target

define program_probability(target : Int) : Real !{} =
    let run <- program_run(target)
    return exp(run[1])

define program_run(target : Int) : Int * Real !{} =
    handle score with weigh[Int](0.0) in
        dependent(target)

define effect_probability(target : Int) : Real !{} =
    handle chance with expectation in
        dependent_draw(target)

property "the effect and a program with one latent give one law" [numbers=float64] forall (target : Int in [0, 1, 2]) =
    expect effect_probability(target) == program_probability(target) within 1e-12

define outcomes() : Real[Fin 3] !{chance} =
    let row <- perform chance.flip(0.5)
    let weights = select(row, [2.0, 1.0, 1.0], [0.0, 0.0, 1.0])
    let column <- choose[3](weights)
    return for i : Fin 3. select(column == i, 1.0, 0.0)

define outcome_law() : Real[Fin 3] !{} =
    handle chance with expectations[3] in
        outcomes()

test "a vector of expectations is the expectation of each entry" [numbers=float64] =
    expect outcome_law() == [0.25, 0.125, 0.625] within 1e-12

# The number of outcomes that a draw resumes.
handler leaves for Chance : Real -> Real [coverage=total, forwards=none, implementation=authored]
    return value =>
        return 1.0
    flip(p : Real) resumes omega =>
        if p == 1.0 then
            resume(true)
        else
            if p == 0.0 then
                resume(false)
            else
                let yes <- resume(true)
                let no <- resume(false)
                return yes + no

define picked(target : Int) : Real !{chance} =
    let index <- choose[5]([0.0, 5.0, 0.0, 2.0, 3.0])
    indicator(index == target)

define choose_probability(target : Int) : Real !{} =
    handle chance with expectation in
        picked(target)

define choose_leaves() : Real !{} =
    handle chance with leaves in
        picked(0)

test "choose draws each index with its normalized weight" [numbers=float64] =
    expect choose_probability(0) == 0.0 within 1e-12
    expect choose_probability(1) == 0.5 within 1e-12
    expect choose_probability(3) == 0.2 within 1e-12
    expect choose_probability(4) == 0.3 within 1e-12

test "choose resumes the three outcomes of positive weight" [numbers=float64] =
    expect choose_leaves() == 3.0 within 1e-12

program flipped(bias : Real, heads : Bool) : Trial -> Trial
    let sides = [1.0 - bias, bias]
    marginalize c : Coin <- Categorical(probs=sides)
        let chance = select(c == 1, 0.9, 0.2)
        observe heads <- Bernoulli(probs=chance)
    return heads

define observed_probability(bias : Real, heads : Bool) : Real !{} =
    let run <- weighed(bias, heads)
    return exp(run[1])

define weighed(bias : Real, heads : Bool) : Bool * Real !{} =
    handle score with weigh[Bool](0.0) in
        flipped(bias, heads)

# Draws the reviewer can run to see a refusal: weights that are all zero,
# a negative weight, and a flip with probability above one.
define all_zero() : Real !{} =
    handle chance with expectation in
        drawn_from([0.0, 0.0, 0.0])

define negative() : Real !{} =
    handle chance with expectation in
        drawn_from([-1.0, 1.0, 1.0])

define above_one() : Real !{} =
    handle chance with expectation in
        flipped_at(1.5)

define drawn_from(weights : Real[Fin 3]) : Real !{chance} =
    let index <- choose[3](weights)
    return real(index)

define flipped_at(p : Real) : Real !{chance} =
    let heads <- perform chance.flip(p)
    indicator(heads)

test "weigh totals the log weight of a program's observations" [numbers=float64] =
    expect observed_probability(0.25, true) == 0.375 within 1e-12
    expect observed_probability(0.25, false) == 0.625 within 1e-12
```
