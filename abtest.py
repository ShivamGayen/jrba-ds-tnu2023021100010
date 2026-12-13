import math
import sys
from statistics import NormalDist

import pandas as pd
from scipy.stats import chisquare, ttest_ind


def load_experiment(path="data/experiment.csv"):
    """Load the A/B experiment dataset."""
    return pd.read_csv(path)


# AI-assisted (Gemini), checked by me
def sample_size_per_group(p_base, mde, alpha=0.05, power=0.80):
    """Calculate required sample size per group for a two-proportion z-test."""
    p1 = p_base
    p2 = p_base + mde
    p_bar = (p1 + p2) / 2.0

    z_a = NormalDist().inv_cdf(1.0 - alpha / 2.0)
    z_b = NormalDist().inv_cdf(power)

    numerator = (
        z_a * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
        + z_b * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))
    )
    n = (numerator / mde) ** 2
    return math.ceil(n)


def srm_check(n_a, n_b):
    """Run a chi-square Sample Ratio Mismatch check against a 50/50 split."""
    _, p_val = chisquare([n_a, n_b])
    return round(float(p_val), 4)


# AI-assisted (Gemini), checked by me
def proportion_test(conv_a, n_a, conv_b, n_b):
    """Two-proportion z-test (pooled SE for z/p-value, unpooled SE for 95% CI)."""
    rate_a = conv_a / n_a
    rate_b = conv_b / n_b
    diff = rate_b - rate_a

    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se_pool = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n_a + 1.0 / n_b))
    z = diff / se_pool if se_pool > 0 else 0.0
    p_value = 2.0 * (1.0 - NormalDist().cdf(abs(z)))

    se_unpooled = math.sqrt(
        (rate_a * (1.0 - rate_a) / n_a) + (rate_b * (1.0 - rate_b) / n_b)
    )
    ci_low = diff - 1.96 * se_unpooled
    ci_high = diff + 1.96 * se_unpooled

    return {
        "rate_a": round(rate_a, 4),
        "rate_b": round(rate_b, 4),
        "diff": round(diff, 4),
        "z": round(z, 3),
        "p_value": round(p_value, 4),
        "ci_low": round(ci_low, 4),
        "ci_high": round(ci_high, 4),
    }


# AI-assisted (Gemini), checked by me
def test_groups(df):
    """Run proportion_test comparing variant B against control A."""
    group_a = df[df["group"] == "A"]
    group_b = df[df["group"] == "B"]
    return proportion_test(
        int(group_a["converted"].sum()),
        len(group_a),
        int(group_b["converted"].sum()),
        len(group_b),
    )


# AI-assisted (Gemini), checked by me
def revenue_test(df):
    """Compare revenue per user (including zeros) between B and A via Welch's t-test."""
    rev_a = df.loc[df["group"] == "A", "revenue"]
    rev_b = df.loc[df["group"] == "B", "revenue"]
    res = ttest_ind(rev_b, rev_a, equal_var=False)
    return {
        "mean_a": round(float(rev_a.mean()), 2),
        "mean_b": round(float(rev_b.mean()), 2),
        "t": round(float(res.statistic), 3),
        "p_value": round(float(res.pvalue), 4),
    }


# AI-assisted (Gemini), checked by me
def segment_report(df, by="device"):
    """Compute conversion lift and Bonferroni-adjusted p-values across segments."""
    segments = sorted(df[by].unique())
    num_segments = len(segments)
    rows = []

    for seg in segments:
        sub = df[df[by] == seg]
        sub_a = sub[sub["group"] == "A"]
        sub_b = sub[sub["group"] == "B"]

        n_a = len(sub_a)
        n_b = len(sub_b)
        conv_a = int(sub_a["converted"].sum())
        conv_b = int(sub_b["converted"].sum())

        res = proportion_test(conv_a, n_a, conv_b, n_b)
        raw_rate_a = conv_a / n_a
        raw_rate_b = conv_b / n_b

        rows.append(
            {
                by: seg,
                "users_a": n_a,
                "users_b": n_b,
                "rate_a_pct": round(raw_rate_a * 100.0, 2),
                "rate_b_pct": round(raw_rate_b * 100.0, 2),
                "diff_pts": round((raw_rate_b - raw_rate_a) * 100.0, 2),
                "p_value": res["p_value"],
                "p_bonferroni": round(min(1.0, res["p_value"] * num_segments), 4),
            }
        )

    return pd.DataFrame(rows).set_index(by)


# AI-assisted (Gemini), checked by me
def main(argv=None):
    """Run the Task 2 A/B test analysis and print summary lines and segment table."""
    if argv is None:
        argv = sys.argv[1:]
    path = argv[0] if argv else "data/experiment.csv"

    df = load_experiment(path)
    n_a = int((df["group"] == "A").sum())
    n_b = int((df["group"] == "B").sum())

    srm_p = srm_check(n_a, n_b)
    needed = sample_size_per_group(0.04, 0.008)
    conv = test_groups(df)
    rev = revenue_test(df)
    table = segment_report(df, by="device")

    print(f"Users: A {n_a}, B {n_b} (SRM p-value {srm_p:.4f})")
    print(f"Needed per group for a 0.8-point lift from 4%: {needed}")
    print(
        f"Conversion: A {conv['rate_a'] * 100:.2f}%, B {conv['rate_b'] * 100:.2f}%, "
        f"lift {conv['diff'] * 100:+.2f} points "
        f"(95% CI {conv['ci_low'] * 100:+.2f} to {conv['ci_high'] * 100:+.2f})"
    )
    print(f"z = {conv['z']:.3f}, p-value = {conv['p_value']:.4f}")
    print(
        f"Revenue per user: A Rs {rev['mean_a']:.2f}, B Rs {rev['mean_b']:.2f} "
        f"(Welch p-value {rev['p_value']:.4f})"
    )
    print(table.to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())