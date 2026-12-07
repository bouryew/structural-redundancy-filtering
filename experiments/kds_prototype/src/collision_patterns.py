"""
E20: Collision pattern analysis.

For the ~22 GT collisions detected in Panda 158-pair survey,
which link-pairs actually collide?

Hypothesis: "base doesn't hit base, end-effector hits end-effector".
Quantify hot spots on the 9x9 link-pair matrix.

E22: Precision analysis.
Of Cascade "narrow-phase fire" decisions, how many are truly needed
(real collisions) vs conservative (false positive)?
"""

import os, glob
import numpy as np
import pandas as pd
from aabb import AABB, load_trajectory, compute_link_positions_traj
from event_kds import kinetic_walk, per_link_kinetic_walk
from soundness_check import segment_segment_distance
from soundness_check_v2 import inflated_static_aabb, inflated_per_waypoint_aabb
from soundness_check_v3 import per_link_aabb_traj
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ENVS = {
    "panda_two":   (2, "t=15.0_RRTConnect_panda_two"),
    "panda_three": (3, "t=15.0_RRTConnect_panda_three"),
    "panda_four":  (4, "t=15.0_RRTConnect_panda_four"),
}
BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"
FIG_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/figures"
R = 0.08


def capsule_pair_details(lp_A, lp_B, r=R):
    """
    Return which specific link-pairs (i, j) collide, at which time.
    Returns list of (link_i, link_j, time_idx).
    """
    n_caps = 8  # 9 link origins → 8 capsules
    T = min(len(lp_A), len(lp_B))
    collisions = []
    for t in range(T):
        for i in range(n_caps):
            p1 = lp_A[t, i]; p2 = lp_A[t, i+1]
            for j in range(n_caps):
                q1 = lp_B[t, j]; q2 = lp_B[t, j+1]
                d = segment_segment_distance(p1, p2, q1, q2)
                if d < 2 * r:
                    collisions.append((i, j, t))
    return collisions


def cascade_prunes(s_A, s_B, wp_A, wp_B, pl_A, pl_B, times):
    if not s_A.overlaps(s_B, margin=0.0):
        return True, "tier1"
    r = kinetic_walk(wp_A, times, wp_B, times, margin=0.0)
    if r["n_events"] == 0:
        return True, "tier2"
    r3 = per_link_kinetic_walk(pl_A, times, pl_B, times, margin=0.0, n_links=9)
    if r3["n_any_overlap_events"] == 0:
        return True, "tier3"
    return False, "narrow"


if __name__ == "__main__":
    print("E20 — Collision pattern analysis + E22 Precision analysis")
    print("=" * 70)

    all_gt_collisions = []   # For E20: (env, task, pair, link_i, link_j, time)
    all_pair_decisions = []  # For E22: (env, task, pair, prune, gt)
    collision_matrix = np.zeros((8, 8), dtype=int)  # 8 capsules per arm

    for env_name, (num_arms, dir_name) in ENVS.items():
        csvs = sorted(glob.glob(os.path.join(BASE_DIR, dir_name, "*.smoothed.csv")))[:20]
        for csv in csvs:
            task = os.path.basename(csv).replace(".smoothed.csv", "")
            try:
                traj, T = load_trajectory(csv, num_arms)
            except Exception:
                continue
            if T < 5:
                continue
            lp = {a: compute_link_positions_traj(traj[a], env_name, a) for a in range(num_arms)}
            s = {a: inflated_static_aabb(lp[a], R) for a in range(num_arms)}
            wp = {a: inflated_per_waypoint_aabb(lp[a], R) for a in range(num_arms)}
            pl = {a: per_link_aabb_traj(lp[a], R) for a in range(num_arms)}

            for a in range(num_arms):
                for b in range(a+1, num_arms):
                    prune, tier = cascade_prunes(s[a], s[b], wp[a], wp[b], pl[a], pl[b], traj["time"])
                    # For E20: get all colliding link-pairs for this pair
                    collisions = capsule_pair_details(lp[a], lp[b])
                    gt = len(collisions) > 0
                    all_pair_decisions.append({
                        "env": env_name, "task": task, "pair": f"{a}-{b}",
                        "prune": prune, "tier": tier, "gt": gt,
                    })
                    for (i, j, t) in collisions:
                        collision_matrix[i, j] += 1
                        all_gt_collisions.append({
                            "env": env_name, "task": task, "pair": f"{a}-{b}",
                            "link_i": i, "link_j": j, "time_idx": t,
                        })

    df_gt = pd.DataFrame(all_gt_collisions)
    df_dec = pd.DataFrame(all_pair_decisions)

    # ============ E20 Report ============
    print(f"\n[E20] {len(df_gt)} link-pair × timestep collision events across {len(df_dec)} pairs")
    n_gt_pairs = df_dec[df_dec["gt"]].shape[0]
    print(f"      {n_gt_pairs} pairs have ≥1 GT collision ({100*n_gt_pairs/len(df_dec):.1f}%)")

    print(f"\n[E20] Top link-pair (i, j) hotspots:")
    # Aggregate collision counts per link-pair (i, j)
    hot = np.argsort(collision_matrix.flatten())[::-1]
    for idx in hot[:15]:
        i, j = idx // 8, idx % 8
        cnt = collision_matrix[i, j]
        if cnt > 0:
            print(f"  Arm A link {i} × Arm B link {j}: {cnt} timesteps")

    # ============ E22 Precision Analysis ============
    print(f"\n[E22] Precision analysis of Cascade decisions:")
    fire_pairs = df_dec[~df_dec["prune"]]
    fire_correct = fire_pairs[fire_pairs["gt"]]
    fire_conservative = fire_pairs[~fire_pairs["gt"]]
    n_fire = len(fire_pairs)
    n_correct = len(fire_correct)
    n_conservative = len(fire_conservative)

    print(f"  Total 'fire narrow-phase' decisions: {n_fire}")
    print(f"    Correctly fired (GT collision):   {n_correct} ({100*n_correct/n_fire:.1f}%)")
    print(f"    Conservatively fired (no GT):     {n_conservative} ({100*n_conservative/n_fire:.1f}%)")
    print(f"    → Precision = {n_correct}/{n_fire} = {100*n_correct/n_fire:.1f}%")
    print(f"\n  Interpretation:")
    print(f"    Higher precision → tighter Cascade (less wasted narrow-phase)")
    print(f"    Room to improve: {n_conservative} pairs could be pruned by tighter bounds")
    print(f"    Current: {100*n_conservative/len(df_dec):.1f}% of all pairs are 'conservative fires'")

    # Save
    out_dir = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results"
    df_gt.to_csv(os.path.join(out_dir, "collision_patterns.csv"), index=False)
    df_dec.to_csv(os.path.join(out_dir, "precision_analysis.csv"), index=False)

    # ============ Heatmap figure ============
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    fig.suptitle("E20+E22 — Collision Patterns & Cascade Precision", fontsize=13, weight='bold')

    # Panel A: heatmap of link-pair collisions
    ax = axes[0]
    im = ax.imshow(collision_matrix, cmap='Reds', aspect='auto')
    ax.set_xticks(range(8))
    ax.set_yticks(range(8))
    ax.set_xticklabels([f"L{i}\n(cap {i})" for i in range(8)])
    ax.set_yticklabels([f"L{i}\n(cap {i})" for i in range(8)])
    ax.set_xlabel("Arm B link (base → end-effector)", fontsize=10)
    ax.set_ylabel("Arm A link", fontsize=10)
    ax.set_title(f"(A) Where do arms actually collide?\n"
                 f"{collision_matrix.sum()} events, hotspot: L{np.unravel_index(collision_matrix.argmax(), collision_matrix.shape)}",
                 fontsize=11)
    for i in range(8):
        for j in range(8):
            v = collision_matrix[i, j]
            if v > 0:
                ax.text(j, i, str(v), ha='center', va='center',
                        color='white' if v > collision_matrix.max()/2 else 'black', fontsize=9)
    plt.colorbar(im, ax=ax, label='# collision timesteps')

    # Panel B: precision breakdown
    ax = axes[1]
    total = len(df_dec)
    parts = ['Prune (correct)', 'Prune (unsound=0)', 'Fire (correct)', 'Fire (conservative)']
    counts = [
        df_dec[(df_dec["prune"]) & (~df_dec["gt"])].shape[0],
        df_dec[(df_dec["prune"]) & (df_dec["gt"])].shape[0],   # should be 0
        n_correct,
        n_conservative,
    ]
    colors = ['#4A9E4E', '#000000', '#2E86AB', '#F79256']
    labels = [f"{p}\n{c} ({100*c/total:.1f}%)" for p, c in zip(parts, counts)]
    wedges, texts = ax.pie(counts, labels=labels, colors=colors, startangle=90,
                            wedgeprops=dict(width=0.55, edgecolor='white', linewidth=2))
    ax.set_title(f"(B) Cascade decision breakdown ({total} pairs)\n"
                 f"Precision of fire decisions: {100*n_correct/n_fire:.1f}%",
                 fontsize=11)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = os.path.join(FIG_DIR, "fig9_collision_precision.png")
    plt.savefig(out, dpi=130, bbox_inches='tight')
    plt.close()
    print(f"\nSaved: {out}")
