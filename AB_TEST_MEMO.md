# Decision Memo: One-Page Checkout A/B Test

**To:** Mr. Senthil Kumar, Owner, Nesavu Handlooms  
**From:** Shivam Gayen, Trainee Data Scientist  
**Subject:** August 2025 One-Page Checkout Experiment Results & Rollout Plan  

## 1. Question
Did replacing our existing multi-step checkout (**Group A**) with the new one-page checkout (**Group B**) during the 4-week August 2025 experiment increase visitor order conversion and revenue per visitor enough to justify rolling it out across Nesavu Handlooms' online store?

## 2. Was the test fair and big enough?
Yes. Before the test, we estimated a 4.0% baseline conversion rate and targeted a 0.8 percentage-point lift (to 4.8%) at 80% statistical power ($\alpha = 0.05$), which required **10,317 visitors per group**. Over the 4-week test period, **24,000 visitors** were randomized into **12,018 in Group A** and **11,982 in Group B**, comfortably exceeding our sample size target. A Sample Ratio Mismatch (SRM) check on the 50/50 split gave **$p = 0.8162$** (well above the $0.01$ alert threshold), confirming that random assignment worked properly and the experiment is valid.

## 3. Results

| Metric | Old Checkout (Group A) | New One-Page Checkout (Group B) | Difference (B vs A) | 95% Confidence Interval | p-value |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Visitors** | 12,018 | 11,982 | -36 | — | 0.8162 (SRM) |
| **Conversion Rate** | 3.88% | 4.63% | **+0.75 pts** | +0.24 to +1.27 pts | **0.0038** ($z = 2.896$) |
| **Revenue per User** | Rs 78.45 | Rs 81.56 | **+Rs 3.11** | — | **0.5886** (Welch $t$) |

Overall conversion improved from **3.88% to 4.63%** (+0.75 percentage points). Because the entire 95% confidence interval (+0.24 to +1.27 points) sits above zero and $p = 0.0038$, this gain is statistically reliable. However, revenue per visitor increased by only **Rs 3.11** ($p = 0.5886$), which is not statistically distinguishable from random noise—indicating that new checkout buyers spent slightly less per order on average.

## 4. Segments

| Device | Users (A / B) | Old Rate (A) | New Rate (B) | Lift (pts) | Raw p-value | Bonferroni p-value |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Android** | 7,137 / 7,089 | 3.43% | 4.70% | **+1.26** | 0.0001 | **0.0003** |
| **Desktop** | 2,981 / 3,022 | 5.29% | 4.46% | -0.83 | 0.1343 | 0.4029 |
| **iOS** | 1,900 / 1,871 | 4.63% | 3.31% | -1.32 | 0.0384 | 0.1152 |

* **Android** (nearly 60% of all visitors) drove the overall win, jumping +1.26 percentage points with a highly reliable Bonferroni-adjusted $p = 0.0003$.
* **Desktop** (-0.83 pts, Bonferroni $p = 0.4029$) showed no statistically significant change.
* **iOS** showed a raw drop of -1.32 percentage points ($p = 0.0384$), but because we evaluated three device segments simultaneously, testing multiple subgroups increases the chance of a false alarm. After applying the Bonferroni correction for 3 tests, **$p = 0.1152$**, so the iOS dip is not statistically reliable on its own.

## 5. Recommendation
1. **Ship the new one-page checkout to all users** (or roll out immediately to Android while running a quick browser QA check on iOS Safari and Desktop). It reliably converts more browsers into buyers (+0.75 percentage points overall; +1.26 points on Android) without hurting overall revenue.
2. **Track Average Order Value (AOV), product mix, and iOS conversion post-launch:** Measure whether the faster checkout encourages impulse purchases of lower-priced items (such as towels or dhotis rather than higher-priced sarees), and monitor iOS conversion over the next 2–3 weeks to verify that the observed dip was random noise rather than a device-specific layout bug.

## 6. Limits
* **Non-festival timing:** The experiment ran in August 2025; customer urgency and cart sizes during major festival weeks (such as Pongal or Deepavali) may behave differently.
* **Smaller non-Android samples:** iOS (3,771 total users) and Desktop (6,003 total users) had smaller sample sizes than Android (14,226 users), giving lower statistical power to detect moderate segment-level changes.
* **Short-term visitor scope:** The data measures initial checkout conversion and order revenue, not post-purchase return rates or repeat customer retention.
