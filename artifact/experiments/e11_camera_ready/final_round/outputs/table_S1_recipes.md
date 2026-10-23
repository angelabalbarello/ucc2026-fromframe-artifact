| Recipe | Class | Slots/trip (draw) | Curve | Declared target | Latent peak p50 (p10-p90), original | Latent peak p50, sensitivity | Holdout episodes | False alerts A0 / A1 / A2, original | False alerts A0 / A1 / A2, sensitivity |
|---|---|---|---|---|---|---|---|---|---|
| N01 | normal | 6 (1/3) | `flat_low` | 0.05 | 0.06 (0.04-0.07) | 0.06 | 9,683 | 0 / 0 / 0 | 0 / 0 / 0 |
| N02 | normal | 6 (1/3) | `flat_low` | 0.06 | 0.06 (0.06-0.06) | 0.06 | 9,642 | 0 / 0 / 0 | 0 / 0 / 0 |
| N03 | normal | 6 (1/3) | `flat_low` | 0.07 | 0.06 (0.06-0.06) | 0.06 | 9,475 | 0 / 0 / 0 | 0 / 0 / 0 |
| A01 | attention | 2 (1/3) | `flat_low` | 0.20 | 0.06 (0.06-0.06) | 0.06 | 3,215 | 0 / 0 / 0 | 0 / 0 / 0 |
| A02 | attention | 2 (1/3) | `flat_low` | 0.18 | 0.06 (0.06-0.06) | 0.06 | 3,212 | 0 / 0 / 0 | 0 / 0 / 0 |
| A03 | attention | 2 (1/3) | `flat_low` | 0.22 | 0.06 (0.06-0.06) | 0.06 | 3,173 | 0 / 0 / 0 | 0 / 0 / 0 |
| L01 | borderline (alert) | 2 (1/3) | `low_bump` | 0.38 | 0.50 (0.47-0.54) | 0.50 | 3,179 | 1,090 / 725 / 5 | 1,090 / 771 / 5 |
| L02 | borderline (alert) | 2 (1/3) | `peak_then_drop` | 0.35 | 0.85 (0.80-0.96) | 0.46 | 3,163 | 3,157 / 2,258 / 1,595 | 223 / 148 / 0 |
| L03 | borderline (alert) | 2 (1/3) | `low_bump` | 0.40 | 0.51 (0.49-0.57) | 0.51 | 3,258 | 1,754 / 1,211 / 7 | 1,754 / 1,291 / 8 |
| C01 | critical (abrupt) | 1 (1/4) | `peak_then_drop` | 0.95 | 1.00 (1.00-1.00) | 1.00 | 1,166 | 0 / 0 / 0 | 0 / 0 / 0 |
| C02 | critical (abrupt) | 1 (1/4) | `sine_then_spike` | 0.92 | 1.00 (0.80-1.00) | 1.00 | 1,235 | 0 / 0 / 0 | 0 / 0 / 0 |
| C03 | critical (abrupt) | 1 (1/4) | `sine_then_spike` | 0.97 | 1.00 (1.00-1.00) | 1.00 | 1,230 | 0 / 0 / 0 | 0 / 0 / 0 |
| C04 | critical (abrupt) | 1 (1/4) | `peak_then_drop` | 0.93 | 1.00 (1.00-1.00) | 1.00 | 1,169 | 0 / 0 / 0 | 0 / 0 / 0 |
| C05 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.92 | 1.00 (0.98-1.00) | 1.00 | 792 | 0 / 0 / 0 | 0 / 0 / 0 |
| C06 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.90 | 1.00 (0.91-1.00) | 1.00 | 794 | 0 / 0 / 0 | 0 / 0 / 0 |
| C07 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.94 | 1.00 (0.98-1.00) | 1.00 | 802 | 0 / 0 / 0 | 0 / 0 / 0 |
| C08 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.91 | 1.00 (0.96-1.00) | 1.00 | 804 | 0 / 0 / 0 | 0 / 0 / 0 |
| C09 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.91 | 1.00 (0.79-1.00) | 1.00 | 821 | 0 / 0 / 0 | 0 / 0 / 0 |
| C10 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.89 | 1.00 (0.97-1.00) | 1.00 | 787 | 0 / 0 / 0 | 0 / 0 / 0 |
| **Total** | | 12 | | | | | 57,600 | 6,001 / 4,194 / 1,607 | 3,067 / 2,210 / 13 |
