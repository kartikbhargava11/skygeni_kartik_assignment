# Project Overview: 
The Sales Win Rate Diagnosis

## The Problem
Win rates dropped over two quarters despite healthy pipeline volume.

## The Goal
To Design a data-driven system to identify exactly where and why the leak is occurring.

## Key Decisions & Architecture
1. Statistical Baseline: I decided to use Z-Scores (Standard Deviations) to compare recent data against a 2023 historical baseline. This distinguishes "random noise" from "systemic failure".

2. Custom Metrics: I moved beyond standard KPIs to build:

    * Dead Weight Ratio (DWR): Measuring if we are spending more time on deals we lose than deals we win.

    * Trust-Gap Multiplier (TGM): Measuring the quality gap between Referrals and Inbound leads.
        
3. Primary Findings (Insights)

    * Finding 1: Inbound lead quality has collapsed (Win rate -3.03 std dev below average).
        
    * Finding 2: "Zombie Deals" are draining resources (Cycle time for lost deals surged to 82 days).
        
    * Finding 3: Referrals are the only resilient source, suggesting a trust gap in marketing leads.

## Software or Tools requirements to run this project?
1. GIT
2. VSCode
3. Python >=3
4. Anaconda Distribution (For Jupyter Notebooks)
5. Google Colab Account (Cloud alternative of Anaconda)
6. Terminal

## How to run this project
1. Clone this project from the clone button up here.
2. Create a virtual environment using command `python -m venv ./venv`
3. Activate the virtual environment `source venv/bin/activate/`
4. Install the required packages `pip install -r requirements.txt`
5. Run command in the terminal `python src/main.py`
6. Checkout the `output` folder for the **Alert Report** and **Anomaly Heatmap** which could be used by the CRO to spot the red flags in the business.

