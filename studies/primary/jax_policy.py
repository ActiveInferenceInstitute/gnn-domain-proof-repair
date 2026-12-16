"""Primary-study decision policies. Only the GNN observation branch reaches these kernels."""

from itertools import product

import jax

from jax import lax

import jax.numpy as jnp

import numpy as np

jax.config.update("jax_enable_x64", True)

def _batch(fn, *values):
    arrays = jax.jit(jax.vmap(fn))(*(jnp.asarray(v) for v in values))
    return jax.tree.map(lambda v: np.asarray(v).tolist(), arrays)

def proof(rows, p, proposed):
    width = max(1, max(len(o["candidates"]) for o in rows))
    features = np.zeros((len(rows), width, 6), dtype=int)
    for i, obs in enumerate(rows):
        scope, diagnostic = obs["scope"], obs["diagnostic"]
        heads = {}
        for j, candidate in enumerate(obs["candidates"]):
            head, key = candidate["head"], candidate["key"]
            reply = obs["check_releases"][key]
            features[i, j] = (
                1,
                heads.setdefault(head, len(heads)),
                diagnostic["head"] == head and (not proposed or diagnostic["scope"] == scope),
                obs["probe_releases"][head],
                reply["accepted"] and reply["scope"] == scope,
                reply["unknown"] and reply["scope"] == scope,
            )

    def schedule(inputs):
        present, head, excluded, probe, accepted, unknown = inputs.T

        def choose(state, _):
            unused, missing, tested, work, winner = state
            eligible = unused & ~missing
            pool = jnp.where(eligible.any() | proposed, eligible, unused)
            selected = jnp.argmax(pool)
            can_check = pool.any() & (winner < 0) & (work + p["check_cost"] <= p["budget"])
            related = head == head[selected]
            # A probe uses one decision step. The next scan sees the paid
            # result, and can check the same candidate or skip the entire head.
            use_probe = (
                can_check
                & proposed
                & ~tested[selected]
                & ((eligible & related).sum() > 1)
                & (work + p["probe_cost"] + p["check_cost"] <= p["budget"])
            )
            use_check = can_check & ~use_probe
            charge = use_check * p["check_cost"] + use_probe * p["probe_cost"]
            event = jnp.where(use_probe, 1, jnp.where(use_check, 2, 0))
            work += charge
            tested |= related & use_probe
            winner = jnp.where(use_check & accepted[selected].astype(bool), selected, winner)
            reject = (use_probe & (probe[selected] == 1)) | (use_check & (unknown[selected] == 1))
            missing |= related & reject
            unused &= ~((jnp.arange(width) == selected) & use_check)
            return (unused, missing, tested, work, winner), (event, selected)

        start = present == 1, excluded == 1, jnp.zeros_like(present, dtype=bool), 0, -1
        final, (events, indices) = lax.scan(choose, start, None, length=2 * width)
        return final[3], final[4], events, indices

    decisions = []
    for obs, cost, winner, events, seq in zip(rows, *_batch(schedule, features), strict=True):
        menu = obs["candidates"]
        trace = []
        for event, idx in zip(events, seq, strict=True):
            if event == 1:
                trace.append(["probe", menu[idx]["head"]])
            elif event == 2:
                trace.append(["check", menu[idx]["key"]])
        decisions.append(
            dict(verified=menu[winner]["key"] if winner >= 0 else None, work=cost, trace=trace)
        )
    return decisions

KERNELS = {"proof-repair": proof}
