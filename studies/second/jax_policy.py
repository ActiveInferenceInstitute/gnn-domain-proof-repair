"""Pure, batched JAX policies. Kernels consume only observations and disclosed parameters."""

from itertools import product

import jax

import jax.numpy as jnp

from jax import lax

jax.config.update("jax_enable_x64", True)

def as_float(x):
    return jnp.asarray(x, dtype=jnp.float64)

def batched(fn, *inputs):
    """Map observations over the seed axis, holding policy settings fixed."""
    values = jax.jit(jax.vmap(fn))(*inputs)
    return jax.device_get(values).tolist()

def proof(rows, p, proposed):
    n = p["nodes"]
    graphs, starts = [], []
    for o in rows:
        if len(o["imports"]) != n or any(
            not 0 <= i < j for j, deps in enumerate(o["imports"]) for i in deps
        ):
            raise ValueError("imports must form an ordered DAG")
        graphs.append([[k in deps for k in range(n)] for deps in o["imports"]])
        starts.append([k in o["manifest"] for k in range(n)])

    def invalidate(graph, manifest):
        def expand(_, affected):
            return affected | jnp.any(graph & affected[None, :], axis=1)

        return lax.fori_loop(0, n if proposed else 1, expand, manifest)

    masks = batched(invalidate, jnp.asarray(graphs), jnp.asarray(starts))
    return [{"checks": [i for i, flag in enumerate(mask) if flag]} for mask in masks]

KERNELS = {"proof-repair": proof}
