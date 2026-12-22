---
title: "Chance and exact laws"
description: "A finite chance effect whose handler returns the exact expectation of a drawing model by resuming once per outcome, and a handler that totals the log weight of a program's observations."
---

```qvr
export effect Chance
    flip : Real -> Bool
    pick[n : Nat] : Real[Fin n] -> Int

export instance chance : Chance

export handler expectation for Chance : Real -> Real [coverage=total, forwards=none, implementation=authored]
    return value =>
        return value
    flip(p : Real) resumes omega =>
        let yes <- resume(true)
        let no <- resume(false)
        return p * yes + (1.0 - p) * no
    pick[n : Nat](weights : Real[Fin n]) resumes omega =>
        let answers <- traverse(for i : Fin n. i, i -> resume(i))
        return matmul(weights, answers)

export handler expectations[m : Nat] for Chance : Real[Fin m] -> Real[Fin m] [coverage=total, forwards=none, implementation=authored]
    return value =>
        return value
    flip(p : Real) resumes omega =>
        let yes <- resume(true)
        let no <- resume(false)
        return p * yes + (1.0 - p) * no
    pick[n : Nat](weights : Real[Fin n]) resumes omega =>
        let answers <- traverse(for i : Fin n. i, i -> resume(i))
        return matmul(weights, answers)

# A draw of an index that resumes only the outcomes of positive weight. The
# entries are visited in order; an entry of positive weight is taken with
# its probability given that no earlier entry was, by a flip, and the last
# entry of positive weight is taken without one. The mass after an entry is
# a sum of the later entries, and so it is exactly zero when they all are.
export define choose[n : Nat](weights : Real[Fin n]) : Int !{chance} =
    let after = for q : Fin n. sum over j : Fin n. select(j > q, weights[j], 0.0)
    fold(for q : Fin n. q, -1, chosen -> q -> taken(weights[q], after[q], chosen, q))

define taken(weight : Real, after : Real, chosen : Int, q : Int) : Int !{chance} =
    if chosen >= 0 || weight <= 0.0 then
        return chosen
    else
        if after <= 0.0 then
            return q
        else
            let take <- perform chance.flip(weight / (weight + after))
            return select(take, q, -1)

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

define dependent_draw(target : Int) : Real !{chance} =
    let row <- perform chance.flip(0.5)
    let weights = select(row, [0.5, 0.25, 0.25], [0.0, 0.0, 1.0])
    let column <- perform chance.pick[3](weights)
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

test "independent flips multiply" =
    expect both_heads_probability() == 1/8 exactly

test "a pick weighs each outcome by its entry under the flip that chose the weights" =
    expect dependent_probability(0) == 1/4 exactly
    expect dependent_probability(1) == 1/8 exactly
    expect dependent_probability(2) == 5/8 exactly

object Trial : FinSet 1
object Coin : FinSet 2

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

test "weigh totals the log weight of a program's observations" [numbers=float64] =
    expect observed_probability(0.25, true) == 0.375 within 1e-12
    expect observed_probability(0.25, false) == 0.625 within 1e-12

test "the expectation of a count is the sum of the outcome probabilities" =
    expect mean_heads() == 3/2 exactly

define outcomes() : Real[Fin 3] !{chance} =
    let row <- perform chance.flip(0.5)
    let weights = select(row, [0.5, 0.25, 0.25], [0.0, 0.0, 1.0])
    let column <- perform chance.pick[3](weights)
    return for i : Fin 3. select(column == i, 1.0, 0.0)

define outcome_law() : Real[Fin 3] !{} =
    handle chance with expectations[3] in
        outcomes()

define outcome_probability(target : Int) : Real !{} =
    let law <- outcome_law()
    return law[target]

property "a vector of expectations is the expectation of each entry" forall (target : Int in [0, 1, 2]) =
    expect outcome_probability(target) == dependent_probability(target) exactly

# The number of outcomes that a draw resumes.
handler leaves for Chance : Real -> Real [coverage=total, forwards=none, implementation=authored]
    return value =>
        return 1.0
    flip(p : Real) resumes omega =>
        let yes <- resume(true)
        let no <- resume(false)
        return yes + no
    pick[n : Nat](weights : Real[Fin n]) resumes omega =>
        let answers <- traverse(for i : Fin n. i, i -> resume(i))
        return sum(answers)

define sparse() : Real[Fin 5] !{} =
    return [0.0, 0.5, 0.0, 0.2, 0.3]

define chosen(target : Int) : Real !{chance} =
    let w <- sparse()
    let index <- choose[5](w)
    indicator(index == target)

define picked(target : Int) : Real !{chance} =
    let w <- sparse()
    let index <- perform chance.pick[5](w)
    indicator(index == target)

define choose_probability(target : Int) : Real !{} =
    handle chance with expectation in
        chosen(target)

define pick_probability(target : Int) : Real !{} =
    handle chance with expectation in
        picked(target)

define choose_leaves() : Real !{} =
    handle chance with leaves in
        chosen(0)

define pick_leaves() : Real !{} =
    handle chance with leaves in
        picked(0)

property "choose draws each index with the probability that pick gives it" [numbers=float64] forall (target : Int in [0, 1, 2, 3, 4]) =
    expect choose_probability(target) == pick_probability(target) within 1e-15

test "choose resumes the three outcomes of positive weight, pick all five" =
    expect choose_leaves() == 3.0 exactly
    expect pick_leaves() == 5.0 exactly
```
