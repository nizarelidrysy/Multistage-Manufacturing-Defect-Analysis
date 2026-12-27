# Diagnostic & Root-Cause Analysis Report
**Project:** Multistage Manufacturing Defect Analysis  
**Author:** Mohamed Lamrani Hnini (Member 2 — Diagnostic & Root Cause Analysis)  
**Data Source:** `data/processed/cleaned_manufacturing.csv` (14,088 rows × 116 columns, 1 Hz, 6 March 2019)  
**Companion Outputs:** `outputs/tables/top_defect_correlations.csv`, `outputs/figures/defect_*.png`

---

## 1. Executive Summary — What Was the Problem?

The factory assembly line produces automotive parts in two continuous stages (**Stage 1:** Machines 1–3 + Combiner → 15 measurements; **Stage 2:** Machines 4–5 → same 15 measurements). Using the cleaned dataset (with **79,593 invalid cells** replaced by `NaN`, including **78,732 invalid output measurements = 18.63%** of all 422,640 output cells), three core problems stand out:

1. **Systematic Undersizing in Stage 1:** 14 of the 15 Stage 1 measurements have a **negative mean signed error** (`Actual − Setpoint < 0`). Only `M4` trends positive (+0.74 mm).
2. **Severe Out-of-Tolerance Rates:** Under the provisional 5% tolerance (0.10 mm floor), **7 out of 12 reliable Stage 1 measurements** and **7 out of 14 reliable Stage 2 measurements** fail **more than 75%** of the time.
3. **High-Severity Priority Point (`M1`):** `M1` is by far the worst defect in both stages—**100.0%** out of tolerance in Stage 1 (MAE **8.87 mm**, bias **−8.87 mm**) and **99.42%** in Stage 2 (MAE **5.13 mm**, bias **−5.13 mm**).

> **Important Data Quality Caveat:** Four measurements have **<50% valid readings** after cleaning (`Stage1 M5: 4.64%`, `Stage1 M7: 37.77%`, `Stage1 M11: 25.66%`, `Stage2 M4: 9.28%`). Their defect statistics should not be treated as conclusive until the factory confirms why the scanner recorded zeros.

---

## 2. Which Items Were Coming Out Defective?

### Data Quality & Defect Severity Overview (Pie Charts)

![Data Quality and Defect Severity Overview](../outputs/figures/defect_pie_overview.png)

* **Output Validity (Left Pie):** Out of 422,640 total output measurement cells, **81.37%** are valid and **18.63%** were invalidated during cleaning (`Actual < 0.01 mm`).
* **Stage 1 Defect Tiers (Center Pie):** Among the 15 points: **7 severe (>75% out of tolerance)**, **2 moderate (5–75%)**, **3 low (<5%)**, and **3 low-data (<50% valid)**.
* **Stage 2 Defect Tiers (Right Pie):** **7 severe**, **3 moderate**, **4 low**, and **1 low-data**.

### Worst-Performing Measurements (Pillar Charts & Table)

![Mean Absolute Error and Signed Error Bias Pillar Charts](../outputs/figures/defect_pillar_errors.png)

| Measurement | Stage 1 MAE (mm) | Stage 1 Bias (mm) | Stage 1 Out-of-Tol (5%) | Stage 2 MAE (mm) | Stage 2 Bias (mm) | Stage 2 Out-of-Tol (5%) | Valid Data Note |
|---|---:|---:|---:|---:|---:|---:|---|
| **M1** | **8.87** | **−8.87** | **100.00%** | **5.13** | **−5.13** | **99.42%** | Reliable both stages — **#1 priority** |
| **M14** | 2.29 | −2.28 | 98.18% | **3.68** | **−3.67** | **97.96%** | **Gets worse in Stage 2** |
| **M6** | 2.28 | −2.24 | 97.28% | 0.53 | +0.53 | 98.71%* | Stage 2 setpoint = 0.01 mm (sensitive to 0.10 mm floor) |
| **M2** | 1.65 | −1.59 | 98.91% | 0.34 | −0.29 | 9.29% | **Improves sharply in Stage 2** |
| **M10** | 0.82 | −0.82 | 99.97% | 0.07 | −0.04 | 1.09% | **Improves sharply in Stage 2** |
| **M0** | 0.80 | −0.79 | 80.77% | 0.78 | +0.76 | 86.99% | Flips from undersized to oversized |
| **M12** | 0.47 | −0.46 | 94.60% | 0.25 | +0.16 | 98.42% | Reliable both stages |
| **M13** | 0.39 | −0.21 | 42.24% | 0.70 | +0.70 | 99.45% | **Gets worse in Stage 2** |

* **Consistently healthy points (<5% out of tolerance across 3%, 5%, and 10%):** Stage 1 `M3` and `M8`; Stage 2 `M9` and `M10`.
* **Stage 2 is not globally better than Stage 1:** It improves `M2`, `M9`, `M10`, and `M12`, but **worsens `M13` and `M14`**.

---

## 3. Why Were They Coming Out Defective? (Root-Cause Analysis)

To investigate root causes, Pearson correlations were computed between all cleaned process/ambient/combiner variables and the **signed error** (`Actual − Setpoint`) for the major defective measurements. Full top-5 results are saved in `outputs/tables/top_defect_correlations.csv`.

![Top Sensor and Material Correlations with Stage 1 M1 and M14](../outputs/figures/defect_pillar_root_causes.png)

### Key Drivers Identified from the Cleaned Data

| Target | Top Positive Drivers (`r > 0`) | Top Negative Drivers (`r < 0`) |
|---|---|---|
| **Stage 1 M1** (−8.87 mm bias) | `Machine2.MaterialTemperature` (**+0.42**), `Machine3.MaterialTemperature` (**+0.41**), `Machine1.MotorAmperage` (**+0.35**) | `Combiner.Temperature2` (**−0.36**), `Machine2.MaterialPressure` (**−0.30**) |
| **Stage 1 M14** (−2.28 mm bias) | `Machine3.MaterialTemperature` (**+0.33**), `Machine3.MotorAmperage` (**+0.25**) | `Combiner.Temperature2` (**−0.28**), `Machine1.Zone1Temperature` (**−0.27**), `Ambient.Temperature` (**−0.24**) |
| **Stage 1 M6** (−2.24 mm bias) | `Machine2.MaterialPressure` (**+0.36**) | `Machine3.MaterialTemperature` (**−0.49**), `Machine2.MaterialTemperature` (**−0.49**), `Machine2.MotorAmperage` (**−0.35**) |
| **Stage 1 M10** (−0.82 mm bias) | `Machine3.MotorRPM` (**+0.54**), `Ambient.Humidity` (**+0.45**) | `Machine1.MotorRPM` (**−0.50**), `Machine1.MaterialTemperature` (**−0.47**), `Machine1.ExitZoneTemperature` (**−0.46**) |
| **Stage 2 M1** (−5.13 mm bias) | `Machine1.MotorAmperage` (**+0.27**), `Ambient.Humidity` (**+0.25**) | `Machine5.Temperature6` (**−0.34**), `Combiner.Temperature2` (**−0.32**), `Machine3.MaterialPressure` (**−0.31**) |
| **Stage 2 M14** (−3.67 mm bias) | `Ambient.Humidity` (**+0.37**) | `Machine3.MaterialPressure` (**−0.39**), `Machine4.Temperature3` (**−0.37**), `Machine3.MaterialTemperature` (**−0.34**) |

### Analysis of Existing Time-Series & Bar Charts

1. **`outputs/figures/machines_over_time.png` (Time Trends):**
   * **Combiner Temperature 2** drops sharply from ~114 °C to ~65 °C at `11:00`, holds low until `~13:15`, and jumps back up to ~105 °C. Because `Combiner.Temperature2` is negatively correlated with `M1` (`r = −0.36`), `M14` (`r = −0.28`), and `Stage2 M1` (`r = −0.32`), this **thermal step-change directly aligns with defect shifts**.
   * **Machine 1 Material Pressure** holds steady (~420) until dropping abruptly to ~370 between `13:19` and `14:10` (shortly after a raw-material change at `13:17:49`).
   * **Machine 3 Motor Amperage** jumps from ~335 to ~362 between `11:57` and `12:40` (shortly after a raw-material change at `11:55:59`), returning toward ~342 afterward.
   * **Ambient Humidity** steadily falls from **17.24** to **13.84** over the 3h 55m window, correlating strongly with **Stage 1 M10** (`r = +0.45`) and **Stage 2 M14** (`r = +0.37`).
   * **Machine 4 Exit Temperature** shows a clear **startup ramp** (~40 °C → ~190 °C before `11:15`), then stabilizes.
2. **`outputs/figures/out_of_tolerance.png` & `outputs/figures/stage_comparison.png`:**
   * Confirm that **M1** dominates error magnitude in both stages, while **M2** and **M10** drop sharply in out-of-tolerance rate between Stage 1 and Stage 2, and **M13/M14** degrade in Stage 2.

---

## 4. Conclusions & Recommendations

1. **Primary Root-Cause Themes:**
   * **Thermal instability** (`Machine 2/3 MaterialTemperature`, `Combiner.Temperature2`, `Machine 4/5` temperatures) is the strongest, most consistent driver across the worst defects (`M1`, `M6`, `M14`, `M2`).
   * **Motor/pressure shifts** (`Machine 1/2/3 MotorAmperage`, `MotorRPM`, `MaterialPressure`) follow raw-material transitions and strongly move `M1`, `M6`, and `M10`.
   * **Ambient drift** (humidity drop from 17.24 → 13.84) is not negligible and shows moderate-to-strong correlation with `M10` and `Stage 2 M14`.
2. **Next Steps for Member 3 (Predictive Modeling):**
   * Prioritize **Stage 1 `M1`, `M14`, `M6`, `M2`, `M10`, `M0`** and include **lagged features** (since raw-material changes lead machine shifts by ~1–2 minutes).
   * Watch for **multicollinearity** among Machines 1–3 (`MaterialTemperature` and `MotorAmperage` move together across parallel machines).
   * Exclude or flag the 4 low-validity measurements (`Stage1 M5, M7, M11`, `Stage2 M4`) so models are not trained on sparse/biased subsets.
3. **Questions to Confirm with the Factory:**
   * Official engineering tolerances for each of the 15 points (especially `Stage2 M6` with setpoint `0.01 mm`).
   * Whether the zero/near-zero scanner readings (`18.63%` of output cells) represent sensor dropouts, part absence, or line stops.
