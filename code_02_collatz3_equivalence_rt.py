# -*- coding: utf-8 -*-
"""code_02.ipynb
"""

# Copyright (c) 2026 Hiroshi Harada
# Licensed under the MIT License.
# Date: May 5, 2026

import numpy as np
import matplotlib.pyplot as plt
import csv

# ---------------------------------------------------------
# Utility: 3-adic specific functions
# ---------------------------------------------------------
def get_valuation_and_sign(n):
    """
    Returns:
        v : 3-adic valuation (NZT position)
        c : sign (+1 or -1) chosen to zero out the NZT
    """
    if n == 0:
        return 0, 1

    temp = n
    v = 0
    while temp % 3 == 0:
        temp //= 3
        v += 1

    t = temp % 3
    c = -1 if t == 1 else 1
    return v, c


def is_power_of_3(n):
    """Check if n is an exact power of 3."""
    if n <= 0:
        return False
    while n % 3 == 0:
        n //= 3
    return n == 1


# ---------------------------------------------------------
# Model A: Shiftless 3-adic Collatz (Integer Arithmetic)
# ---------------------------------------------------------
def generate_shiftless_3adic_history(seed, steps):
    """
    Generates the Shiftless Collatz-3 trajectory:
        n_{k+1} = 4n_k + c_k * 3^{v_k}
    Stops when a 3-power (Jackpot) is reached.
    """
    n = seed
    history = []

    for _ in range(steps + 1):
        history.append(n)

        # Jackpot → stop evolution
        if is_power_of_3(n):
            break

        v, c = get_valuation_and_sign(n)
        n = 4 * n + c * (3 ** v)

    return history


# ---------------------------------------------------------
# Model B: True RT Polynomial in Z[x] (Delayed Carry)
# ---------------------------------------------------------
def generate_rt_polynomial_history(seed, steps):
    """
    Generates trajectory using polynomial arithmetic in Z[x].
    Carries are NOT propagated; they accumulate as |coeff| > 2.
    P_{k+1}(x) = (x+1)P_k(x) + c_k * x^{v_k}
    """

    # Convert seed to base-3 trits (LSB at index 0)
    temp = seed
    trits = []
    if temp == 0:
        trits = [0]
    while temp > 0:
        trits.append(temp % 3)
        temp //= 3

    p = np.array(trits, dtype=np.int64)

    history_vals = []
    history_max_coeffs = []

    for _ in range(steps + 1):

        # Evaluate P(3) to obtain the integer (carry release)
        val = sum(int(coeff) * (3 ** i) for i, coeff in enumerate(p))
        history_vals.append(val)

        # Track maximum coefficient magnitude (delayed carry energy)
        history_max_coeffs.append(int(np.max(np.abs(p))) if len(p) > 0 else 0)

        # Get valuation and sign from the evaluated integer
        v, c = get_valuation_and_sign(val)

        # Polynomial multiplication: P(x)*(x+1)
        shifted = np.zeros(len(p) + 1, dtype=np.int64)
        shifted[1:] = p

        original = np.zeros(len(p) + 1, dtype=np.int64)
        original[:-1] = p

        # Z[x] addition (no carry propagation)
        p_next = shifted + original

        # Inject noise term c * x^v
        if v >= len(p_next):
            ext = np.zeros(v + 1, dtype=np.int64)
            ext[:len(p_next)] = p_next
            p_next = ext

        p_next[v] += c

        p = p_next

    return history_vals, history_max_coeffs


# ---------------------------------------------------------
# Utility: Export Verification Results (CSV & High-Res PNG)
# ---------------------------------------------------------
def export_rt_verification_results(seed, steps):
    """
    Verifies:
        Shiftless Collatz-3 (integer)
        == RT polynomial evaluated at x=3
    and exports results to CSV and PNG.
    """

    hist_sft = generate_shiftless_3adic_history(seed, steps)
    hist_rt_vals, hist_rt_coeffs = generate_rt_polynomial_history(seed, steps)

    # Align lengths (Shiftless may stop early at Jackpot)
    max_len = min(len(hist_sft), len(hist_rt_vals))

    cell_text = []
    for k in range(max_len):
        sft_n = hist_sft[k]
        rt_val = hist_rt_vals[k]
        max_coeff = hist_rt_coeffs[k]

        status = "MATCH" if sft_n == rt_val else "FAIL"

        cell_text.append([str(k), str(sft_n), str(rt_val), str(max_coeff), status])

    col_labels = ["Step k", "Shiftless N", "RT P(3)", "Max |Coeff|", "Status"]

    # --- Export CSV ---
    csv_filename = f"equivalence_rt_3adic_seed_{seed}.csv"
    with open(csv_filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(col_labels)
        writer.writerows(cell_text)

    print(f"Success! Exported numerical data to: {csv_filename}")

    # --- Export PNG ---
    fig_height = max(6, max_len * 0.3)
    fig, ax = plt.subplots(figsize=(12, fig_height), dpi=300)
    ax.axis("tight")
    ax.axis("off")

    table = ax.table(cellText=cell_text, colLabels=col_labels,
                     loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.5)

    # Header styling
    for j in range(len(col_labels)):
        table[0, j].set_text_props(weight="bold", color="white")
        table[0, j].set_facecolor("#333333")

    # Data row styling
    for i in range(1, max_len + 1):
        for j in range(len(col_labels)):
            if i % 2 == 0:
                table[i, j].set_facecolor("#f9f9f9")

            # Highlight delayed carry accumulation (|coeff| > 2)
            coeff_val = int(cell_text[i - 1][3])
            if j == 3 and coeff_val > 2:
                table[i, j].set_facecolor("#e8f5e9")
                table[i, j].set_text_props(weight="bold", color="#2e7d32")

    plt.suptitle(
        f"RT Polynomial Equivalence Verification (3-adic Seed: {seed})",
        fontsize=16, fontweight="bold", y=0.98
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])

    png_filename = f"equivalence_rt_3adic_seed_{seed}.png"
    plt.savefig(png_filename, dpi=300, bbox_inches="tight", facecolor="white")
    print(f"Success! Exported rendered table to: {png_filename}")

    plt.close()


# ---------------------------------------------------------
# Main Execution
# ---------------------------------------------------------
def main(seed=8, steps=25):
    print("Initiating True RT (Redundant Ternary) equivalence verification...")
    export_rt_verification_results(seed, steps)


if __name__ == "__main__":
    main(seed=28, steps=25)

