## Havlena-Odeh & Campbell Material Balance Plotter.

## Overview
This Python project automates the calculation and visualization of the Material Balance Equation (MBE) for reservoir engineering. It processes historical reservoir production and PVT data to mathematically derive the Original Oil In Place (OOIP, $N$) and gas-cap size ($m$). Furthermore, it features an automated diagnostic engine that uses regression analysis to match field data against theoretical type-curves, eliminating the need for arbitrary drive-mechanism assumptions.

## Petroleum Engineering Core Concepts Applied
* **Material Balance:** Volumetric tracking of underground withdrawals ($F$), oil expansion ($E_o$), gas expansion ($E_g$), and total expansion including formation/water compressibility ($E_t$).
* **Automated Diagnostics:** Utilizing linear and polynomial regression (`numpy.poly1d`) to evaluate the first and second derivatives of field data trends, classifying the drive mechanism programmatically.
* **Type-Curve Matching:** Overlaying smoothed historical data against theoretical baselines (e.g., Pure Depletion vs. Active Aquifer) for visual validation.

## Why Dual Diagnostics?
Instead of relying on a single model, this script runs two industry-standard evaluations simultaneously:
* **1. Quantitative Solver (Havlena-Odeh):** Isolates the variables by plotting $F/E_o$ vs $E_g/E_o$. The script calculates the line of best fit where the y-intercept yields the OOIP ($N$) and the slope reveals the relative size of the initial gas cap ($m$).
* **2. Qualitative Validation (Campbell Plot):** Plots $F/E_t$ vs $F$ to diagnose the primary drive mechanism. A horizontal baseline confirms volumetric pure depletion, while an upward deviating curve signals the presence and strength of an active water aquifer. The script's automated engine categorizes this slope as Weak, Moderate, or Strong.

## Tech Stack
* **Python:** Core engineering logic.
* **Pandas:** Time-series data ingestion and DataFrame manipulation.
* **NumPy:** Array manipulation and polynomial smoothing (`polyfit`, `poly1d`).
* **SciPy:** Linear regression modeling (`linregress`).
* **Matplotlib:** Generation of academic-grade, multi-panel diagnostic dashboards.

## How to Run
1. Clone the repository: `git clone https://github.com/YourUsername/mbal-diagnostics.git`
2. Install dependencies: `pip install -r requirements.txt`
3. Place your production data in the root folder following the format of `field_data.csv`.
4. Run the script: `python mbal_solver.py`

## Results Interpretation
*(Include a screenshot of your `mbal_dashboard_final.png` here)*
When executed, the script outputs the exact OOIP and gas-cap parameters to the terminal alongside an automated drive diagnosis. A 2-panel dashboard (`mbal_dashboard_final.png`) will be generated and saved to your directory:
* **Panel 1 (Havlena-Odeh):** A clear linear trend validates the material balance model.
* **Panel 2 (Campbell Plot):** A horizontal baseline indicates pure depletion, while an upward deviating curve signals the presence and strength of an active water aquifer.
