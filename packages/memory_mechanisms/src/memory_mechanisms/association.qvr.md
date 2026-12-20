---
title: "Associations between cues and contents"
description: "Cue-weighted sums over stored traces, outer-product association matrices, and binary Hopfield networks for storing and completing patterns."
---

Many models of memory retrieve a sum of the stored contents, each weighted by how well it matches the cue. This module computes such sums in two ways, from a list of stored traces and from a matrix that accumulates them.

## Sums over traces

Let $t_1, \ldots, t_N$ be the traces, $m(q, t)$ the match between a cue and a trace, and $v(t)$ its content. `pool` computes

$$E(q) = \sum_{i=1}^{N} m(q, t_i)\, v(t_i).$$

It takes the match as a function, along with a function that adds a weighted trace to the total, so the contents may be numbers, vectors, or records of several quantities. The traces are a list, so they may be of any type, such as records that keep an identifier for each occurrence, and they are added from first to last. The weights are not normalized and may be negative. When the traces are numerical vectors, [`memory_mechanisms.traces.echo`](traces.qvr.md#the-echo-in-minerva-2) computes the same kind of sum as a product of a matrix and a vector.

## Association matrices

Suppose that trace $i$ has a key $k_i$, a content $v_i$, and a gain $g_i$, and that the match is the inner product of the key and the cue. Then

$$E(q) = \sum_i g_i\, v_i\, (k_i^{\top} q) = B q, \qquad B = \sum_i g_i\, v_i k_i^{\top}.$$

`bind` adds one term $g\, v k^{\top}$ to $B$, and `read` computes $Bq$. The matrix has a fixed size no matter how many items are stored, but the individual traces cannot in general be recovered from it. More generally, the match may be $\phi(k)^{\top} \phi(q)$ for a fixed function $\phi$, in which case $\phi(k)$ and $\phi(q)$ are passed in place of $k$ and $q$.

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

In the network of [Hopfield (1982)](https://doi.org/10.1073/pnas.79.8.2554), a pattern is a vector of zeros and ones. Storing the patterns $v^{1}, \ldots, v^{P}$ gives the weights

$$T_{ij} = \begin{cases} \sum_p (2 v^{p}_i - 1)(2 v^{p}_j - 1) & i \neq j\\ 0 & i = j, \end{cases}$$

to which `bind_binary` adds one pattern. During retrieval, one unit at a time is updated. `update_site` sets the chosen unit to 1 if $\sum_j T_{ij} v_j$ is above its threshold and to 0 if it is below, and it leaves the unit unchanged at equality.

## Examples

With keys $(1, 2)$ and $(-1, 1)$, contents $(2, -1)$ and $(0, 3)$, gains $1$ and $1/2$, and cue $(1, -1)$, the matches are $-1$ and $-2$, and the sum is $-(2, -1) - (0, 3) = (-2, -2)$. `pool` over the two traces, as records of a key, a content and a gain, gives the same sum as `read` from the matrix that `bind` builds.

A network that stores $(1, 1, 0)$ and starts from $(1, 0, 0)$ completes the pattern when the second unit is updated.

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

## References

- Hopfield, J. J. (1982). Neural networks and physical systems with emergent collective computational abilities. *Proceedings of the National Academy of Sciences*, 79(8), 2554–2558. [doi:10.1073/pnas.79.8.2554](https://doi.org/10.1073/pnas.79.8.2554)
