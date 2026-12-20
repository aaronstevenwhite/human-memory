---
title: Reading a weighted response
description: A step has two possible actions. The mass of the selected action is its branch weight.
---

A step has two possible actions. The mass of the selected action is its branch weight.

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
