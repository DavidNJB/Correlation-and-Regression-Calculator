# Adstats Final Project: Correlation and Regression Calculator

An interactive web app, built with Python and Dash, that computes **Pearson correlation**, **Spearman rank correlation** and **simple linear regression** from data you type in. It shows the full step-by-step computation tables, interprets the result, plots the regression line and can forecast new values.

Made as the final project for an Advanced Statistics course.

## Features

- **Pearson correlation (r)** with a full computation table (deviations, cross-products and squares)
- **Simple linear regression** with its own computation table, slope, intercept and the resulting equation `Y = a + bx`
- **Regression plot** of the data points and the fitted line (Plotly)
- **Forecasting:** enter an X value and get the predicted Y
- **Spearman rank correlation (rs)** with ranks, differences `d` and `d²`, including average ranks for tied values
- **Plain-language interpretation** of each result, such as *High Positive Correlation*
- **Flexible input:** values separated by commas or spaces, as decimals or as fractions (e.g. `1/2`)
- **Download** any computation table as a CSV file
- Input validation with clear error messages

## Interpretation scale

| \|r\| | Strength |
|---|---|
| 1.00 | Perfect |
| 0.91 to 0.99 | Very High |
| 0.71 to 0.90 | High |
| 0.51 to 0.70 | Moderate |
| 0.31 to 0.50 | Low |
| 0.01 to 0.30 | Negligible |
| 0.00 | No Correlation |

The sign of r gives the direction (Positive or Negative).

## Formulas used

- **Pearson:** `r = Σ(xi - x̄)(yi - ȳ) / √(Σ(xi - x̄)² · Σ(yi - ȳ)²)`
- **Slope:** `b = (nΣxy - ΣxΣy) / (nΣx² - (Σx)²)`
- **Intercept:** `a = ȳ - b·x̄`
- **Spearman:** `rs = 1 - 6Σd² / (n(n² - 1))`

## Tech stack

- Python 3
- [Dash](https://dash.plotly.com/) for the web interface
- [Plotly](https://plotly.com/python/) for the chart
- [pandas](https://pandas.pydata.org/) and [NumPy](https://numpy.org/) for the calculations and tables

## Installation

```bash
git clone https://github.com/DavidNJB/adstats-final-project.git
cd adstats-final-project
pip install dash pandas numpy plotly
```

## Usage

```bash
python Adstats_FinalProj.py
```

The app opens in your browser at `http://127.0.0.1:8050`.

1. Enter the **Y** values and the **X** values (same number of each).
2. Choose **Pearson + Linear Regression** or **Rank Correlation**.
3. Click **Compute**.

### Example

| Field | Value |
|---|---|
| X | `1, 2, 3, 4, 5` |
| Y | `2, 4, 5, 4, 5` |
| Method | Pearson + Linear Regression |

Result: `r = 0.7746` (High Positive Correlation) and the equation `Y = 2.20 + 0.60x`. Forecasting X = 6 gives Y = 5.80.

## Limitations

- Mixed fractions such as `1 1/2` are not supported; use `3/2` or `1.5`
- The Spearman shortcut formula is exact only when there are no tied values; with ties it is an approximation
- Simple (one-variable) regression only

## Ideas for improvement

- Add the coefficient of determination (R²) to the regression output
- Show significance tests for the correlation
- Support importing data from a CSV file
- Add a screenshot of the app to this README

## Author

[DavidNJB](https://github.com/DavidNJB)
