---
title: Reading a weighted response
description: A step has two possible actions. The mass of the selected action is its branch weight.
---

This example computes the probability that a law of weighted branches assigns to one action. A step has two possible actions, recalling an item with weight $3/4$ and omitting it with weight $1/4$, and both leave the state unchanged. Since these weights already sum to one, `mass` applied to the condition that selects the recall action returns its branch weight, $3/4$, which the test checks exactly.

```qvr
import interaction as I
import std.data as D

define selected(state : Int, action : String) : Bool !{} =
    return action == "recall"

define probability() : Real !{} =
    let yes : I.Branch[Int, String] = {weight = 0.75, state = 0, action = "recall"}
    let no : I.Branch[Int, String] = {weight = 0.25, state = 0, action = "omit"}
    I.mass[Int, String](selected, D.Cons(yes, D.Cons(no, D.Nil)))

test "the selected action has three quarters of the mass" =
    expect probability() == 3/4 exactly
```
