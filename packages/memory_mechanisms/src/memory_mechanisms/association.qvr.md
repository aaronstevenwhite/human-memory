---
title: "Associations between cues and contents"
description: "Cue-weighted sums over stored traces, outer-product association matrices, and the binary attractor network of Hopfield (1982) for storing and completing patterns."
---

A model of memory must say what a cue retrieves from a memory that holds many traces. In a large class of models, the cue retrieves a sum of the stored contents in which each content is weighted by the match between its trace and the cue. This module computes that sum in two ways: (i) from a list of the stored traces; and (ii) from a matrix that accumulates the traces as they are stored. It then specializes the matrix to the binary attractor network of [Hopfield (1982)](https://doi.org/10.1073/pnas.79.8.2554).

## Sums over traces

Let $t_1, \ldots, t_N$ be the traces, $m(q, t)$ the match between a cue $q$ and a trace $t$, and $v(t)$ the content of $t$. The cue-weighted sum is

$$E(q) = \sum_{i=1}^{N} m(q, t_i)\, v(t_i).$$

`pool` computes $E(q)$ as a left fold over a list of traces, so the terms are added from the first trace to the last. Its arguments are, in order, the zero of the sum, a function `accumulate` that adds one weighted trace to a running total, the function `match`, the cue and the list. Since the caller supplies `accumulate`, the content may be a number, a vector or a record of several quantities, and since the traces are a list, a trace may be of any type, such as a record that keeps an identifier for each occurrence.

`pool` neither normalizes the weights nor restricts their sign, and an empty list returns the zero that was passed. When the traces are numerical vectors of one length, [`memory_mechanisms.traces.echo`](traces.qvr.md#the-echo-in-minerva-2) computes a sum of the same form over the rows of a matrix.

## Association matrices

Suppose that trace $i$ has a key $k_i \in \mathbb{R}^m$, a content $v_i \in \mathbb{R}^n$ and a gain $g_i$, and that the match is the inner product of the key and the cue. The sum then factors through a single $n \times m$ matrix $B$, since

$$E(q) = \sum_i g_i\, v_i\, (k_i^{\top} q) = B q, \qquad B = \sum_i g_i\, v_i k_i^{\top}.$$

`bind` adds one term $g\, v k^{\top}$ to a matrix, and `read` computes $Bq$. `bind` takes the matrix, the key, the content and the gain, in that order, so the key indexes the columns of the matrix and the content indexes its rows. `dot` is the inner product of two vectors of one length. The dimension parameters make the type checker reject a key or cue whose length differs from the number of columns, and a content whose length differs from the number of rows.

The matrix has a fixed size however many traces are stored, but the individual traces cannot in general be recovered from it. The match may also be $\phi(k)^{\top} \phi(q)$ for a fixed function $\phi$, in which case the caller passes $\phi(k)$ and $\phi(q)$ in place of $k$ and $q$.

The following block defines `pool`, `bind`, `read` and `dot`.

```qvr
import std.data as D

export define pool[T : Type, Q : Type, V : Type](zero : V, accumulate : V * Real * T -> V !{}, match : Q * T -> Real !{}, cue : Q, traces : D.List[T]) : V !{} =
    D.fold_left[T, V](add, zero, traces)
where
    define add(total : V, trace : T) : V !{} =
        let weight <- match(cue, trace)
        accumulate(total, weight, trace)

export define bind[n : Nat, m : Nat](store : Real[Fin n, Fin m], key : Real[Fin m], value : Real[Fin n], gain : Real) : Real[Fin n, Fin m] !{} =
    return store + gain * outer(value, key)

export define read[n : Nat, m : Nat](store : Real[Fin n, Fin m], cue : Real[Fin m]) : Real[Fin n] !{} =
    return matmul(store, cue)

export define dot[n : Nat](left : Real[Fin n], right : Real[Fin n]) : Real !{} =
    return sum(left * right)
```

## Binary attractor networks

In the network of Hopfield (1982), a pattern is a vector of zeros and ones over $n$ units. Storing the patterns $v^{1}, \ldots, v^{P}$ gives the symmetric weights

$$T_{ij} = \begin{cases} \sum_p (2 v^{p}_i - 1)(2 v^{p}_j - 1) & i \neq j\\ 0 & i = j. \end{cases}$$

`bind_binary` adds one pattern to a weight matrix: it centers the pattern to $\pm 1$, adds the outer product of the centered pattern with itself, and sets the diagonal of the result to zero. It thus clears any nonzero diagonal in the matrix it is given, and it does not check that the entries of the pattern are 0 or 1.

During retrieval, Hopfield's units are updated one at a time. `update_site` computes the field $\sum_j T_{ij} v_j$ for every unit and, for each unit that the Boolean vector `chosen` selects, sets the unit to 1 if its field is above its threshold and to 0 if its field is below. A unit whose field equals its threshold keeps its value, a case that Hopfield's update rule leaves open. Selecting a single unit gives the asynchronous update of the source. Selecting several updates them all from the same fields, which is a synchronous update and a different dynamics.

## Examples

The first two tests check that the two computations of the cue-weighted sum agree on one case. With keys $(1, 2)$ and $(-1, 1)$, contents $(2, -1)$ and $(0, 3)$, gains $1$ and $1/2$, and cue $(1, -1)$, the matches are $-1$ and $-2$, and the sum is $-(2, -1) - (0, 3) = (-2, -2)$. `read` returns this vector from the matrix that two calls of `bind` build, and `pool` returns it from the two traces as records of a key, a content and a gain. The agreement for all keys, contents and cues follows from the factorization above, which the tests do not establish beyond this case.

The third test illustrates pattern completion. A network that stores $(1, 1, 0)$ has $T_{21} = 1$, so from the state $(1, 0, 0)$ with thresholds of zero the second unit has field 1 and is set to 1, which restores the stored pattern.

The first block below defines `bind_binary` and `update_site`, followed by three tests. The second block pins two behaviors that the signatures permit. On the weights that store $(1, 1, 0)$, updating every site of $(1, 0, 1)$ in one call gives $(0, 0, 0)$, while three calls that update sites 1, 2 and 3 in turn give $(0, 0, 1)$, so selecting several sites is a synchronous update with a different result from Hopfield's asynchronous one. `bind_binary` also accepts the pattern $(0.5, 1)$, whose half entry is centered to zero, so that the stored matrix is zero.

```qvr
export define bind_binary[n : Nat](store : Real[Fin n, Fin n], bits : Real[Fin n]) : Real[Fin n, Fin n] !{} =
    let centered = 2.0 * bits - 1.0
    let delta <- bind[n, n](store, centered, centered, 1.0)
    let diagonal = diag(0.0 * bits + 1.0)
    return select(diagonal == 1.0, 0.0, delta)

export define update_site[n : Nat](store : Real[Fin n, Fin n], bits : Real[Fin n], threshold : Real[Fin n], chosen : Bool[Fin n]) : Real[Fin n] !{} =
    let field <- read[n, n](store, bits)
    let replacement = select(field > threshold, 1.0, select(field < threshold, 0.0, bits))
    return select(chosen, replacement, bits)

define association_fixture(index : Int) : Real !{} =
    let first <- bind[2, 2]([[0.0, 0.0], [0.0, 0.0]], [1.0, 2.0], [2.0, -1.0], 1.0)
    let second <- bind[2, 2](first, [-1.0, 1.0], [0.0, 3.0], 0.5)
    let result <- read[2, 2](second, [1.0, -1.0])
    return result[index]

test "binding and contraction sum contributions from two overlapping cues" [numbers=float64] =
    expect association_fixture(0) == -2.0 within 1e-14
    expect association_fixture(1) == -2.0 within 1e-14

family Stored : Type = {key : Real[Fin 2], value : Real[Fin 2], gain : Real}

define key_match(cue : Real[Fin 2], trace : Stored) : Real !{} =
    dot[2](trace.key, cue)

define add_content(total : Real[Fin 2], weight : Real, trace : Stored) : Real[Fin 2] !{} =
    return total + weight * trace.gain * trace.value

define pooled_fixture(index : Int) : Real !{} =
    let first : Stored = {key = [1.0, 2.0], value = [2.0, -1.0], gain = 1.0}
    let second : Stored = {key = [-1.0, 1.0], value = [0.0, 3.0], gain = 0.5}
    let result <- pool[Stored, Real[Fin 2], Real[Fin 2]]([0.0, 0.0], add_content, key_match, [1.0, -1.0], D.Cons(first, D.Cons(second, D.Nil)))
    return result[index]

test "a sum over the stored traces equals the readout of their association matrix" [numbers=float64] =
    expect pooled_fixture(0) == -2.0 within 1e-14
    expect pooled_fixture(1) == -2.0 within 1e-14

define hopfield_fixture(index : Int) : Real !{} =
    let memory <- bind_binary[3]([[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]], [1.0, 1.0, 0.0])
    let result <- update_site[3](memory, [1.0, 0.0, 0.0], [0.0, 0.0, 0.0], [false, true, false])
    return result[index]

test "a single asynchronously selected bit completes the stored pattern" [numbers=float64] =
    expect hopfield_fixture(0) == 1.0 within 1e-14
    expect hopfield_fixture(1) == 1.0 within 1e-14
    expect hopfield_fixture(2) == 0.0 within 1e-14
```

```qvr
define stored_pattern() : Real[Fin 3, Fin 3] !{} =
    bind_binary[3]([[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]], [1.0, 1.0, 0.0])

define synchronous(index : Int) : Real !{} =
    let memory <- stored_pattern()
    let result <- update_site[3](memory, [1.0, 0.0, 1.0], [0.0, 0.0, 0.0], [true, true, true])
    return result[index]

define asynchronous(index : Int) : Real !{} =
    let memory <- stored_pattern()
    let first <- update_site[3](memory, [1.0, 0.0, 1.0], [0.0, 0.0, 0.0], [true, false, false])
    let second <- update_site[3](memory, first, [0.0, 0.0, 0.0], [false, true, false])
    let third <- update_site[3](memory, second, [0.0, 0.0, 0.0], [false, false, true])
    return third[index]

define fractional_pattern(row : Int, column : Int) : Real !{} =
    let memory <- bind_binary[2]([[0.0, 0.0], [0.0, 0.0]], [0.5, 1.0])
    let entries = memory[row]
    return entries[column]

test "several chosen sites update together, unlike one site at a time" [numbers=float64] =
    expect synchronous(0) == 0.0 within 0
    expect synchronous(1) == 0.0 within 0
    expect synchronous(2) == 0.0 within 0
    expect asynchronous(0) == 0.0 within 0
    expect asynchronous(1) == 0.0 within 0
    expect asynchronous(2) == 1.0 within 0

test "a pattern entry of one half is centered to zero and stores nothing" [numbers=float64] =
    expect fractional_pattern(0, 0) == 0.0 within 0
    expect fractional_pattern(0, 1) == 0.0 within 0
    expect fractional_pattern(1, 0) == 0.0 within 0
    expect fractional_pattern(1, 1) == 0.0 within 0
```

## Binary attractor associations

For each stored binary pattern $v_i$, translate both the key and the value to $2v_i-1$. Encode by an outer product with unit gain and then set the diagonal to zero, as in Equation 2 of [Hopfield (1982)](../memory_mechanisms.qvr.md#hopfield-1982). The read is the postsynaptic field $Bv$ for the current binary state $v$. On an asynchronous attempt, only the selected site changes, according to the sign of its field relative to its threshold (Equation 1), and the implementation retains the old bit when the field equals the threshold.

On a fixed schedule of site attempts and away from ties, this preserves the entire trajectory of binary states. A distribution over schedules preserves the induced distribution over trajectories if both representations use the same clock law. The first test of [this module](#examples) stores one pattern and fixes the first attempted site. The physical clock, clipped synapses, and the asymmetric extension to sequences are outside that check.

## References

- Hopfield, J. J. (1982). Neural networks and physical systems with emergent collective computational abilities. *Proceedings of the National Academy of Sciences*, 79(8), 2554–2558. [doi:10.1073/pnas.79.8.2554](https://doi.org/10.1073/pnas.79.8.2554)
