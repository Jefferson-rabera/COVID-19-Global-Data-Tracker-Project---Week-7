# COVID-19 Global Data Tracker

This project analyzes global COVID-19 data using multiple CSV datasets from [CSSEGISandData/COVID-19](https://github.com/CSSEGISandData/COVID-19).  
It automatically discovers all CSV files in your working directory, selects the best dataset for each visualization, and generates comprehensive charts and reports.

---

## Features

- **Automatic CSV Discovery:** Finds all CSV files in your project folder and subfolders.
- **Priority Dataset Selection:** Uses priority logic to select the most appropriate dataset for each analysis.
- **Data Cleaning:** Standardizes column names, handles duplicates, and calculates death rates.
- **Visualizations:**
  - **Line Charts:** Cases and deaths over time (uses the best available time series dataset).
  - **Bar Charts:** Top countries by total cases.
  - **Heatmaps:** Correlation analysis of numeric features.
  - **Vaccination Progress:** Line and pie charts (if vaccination data is available).
  - **Choropleth Map:** Global case density visualization (if country codes are available).
- **Comprehensive Reporting:** Generates a TXT report summarizing dataset details and key insights.
- **Robust Error Handling:** Skips visualizations if required columns are missing and prints clear warnings.

---

## Usage

1. **Place your COVID-19 CSV datasets** in the project folder.
2. **Run the script:**
   ```bash
   python Data analysis project week 7.py
   ```
3. **Check the `analysis_results` folder** for:
   - PNG charts (line, bar, heatmap, pie, choropleth)
   - `analysis_report.txt` (summary report)

---

## How It Works

- The script scans for all CSV files and prints their names.
- For each visualization (e.g., line chart), it checks each CSV (in priority order) for required columns (`date`, `Confirmed`, `Deaths`).
- If a suitable file is found, it generates the chart; otherwise, it prints a warning.
- All results are saved in the `analysis_results` folder.

---

## Requirements

- Python 3.7+
- Libraries: `pandas`, `matplotlib`, `seaborn`, `numpy`, `plotly`
- For choropleth map export: `kaleido` (install with `pip install kaleido`)

---

## Customization

- To add new visualizations or change priority, edit the `priority_files` list and the analysis functions in the script.
- The script is robust to missing columns and will skip visualizations if the data is not available.

---

## Example Output

- `analysis_results/line_chart_cases.png` — Line chart of cases over time
- `analysis_results/line_chart_deaths.png` — Line chart of deaths over time
- `analysis_results/top_countries_barchart.png` — Bar chart of top countries
- `analysis_results/correlation_heatmap.png` — Correlation heatmap
- `analysis_results/vaccination_progress.png` — Vaccination progress (if available)
- `analysis_results/vaccinated_pie_chart.png` — Pie chart of vaccinated population (if available)
- `analysis_results/cases_choropleth.png` — Choropleth map (if available)
- `analysis_results/analysis_report.txt` — Text summary report

---

## License

This project is for educational and analytical purposes.  
Data sources: [CSSEGISandData/COVID-19](https://github.com/CSSEGISandData/COVID-19)
                

---