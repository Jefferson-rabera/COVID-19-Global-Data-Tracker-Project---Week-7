# The Covid 19 Global data tracker
# The data used is from the https://github.com/CSSEGISandData/COVID-19

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os
import glob
from datetime import datetime
import warnings
import plotly.express as px
warnings.filterwarnings('ignore')

plt.style.use('default')
sns.set_palette("husl")


# Checking for the available CSV files from the working folder
def discover_csv_files():
    print(" Discovering CSV files (since there are more datasets in the folder...)")
    csv_files = glob.glob('**/*.csv', recursive=True)
    if not csv_files:
        print("No CSV files found in current directory or subdirectories!")
        return []
    print(f" Found {len(csv_files)} CSV files:")
    for i, file in enumerate(csv_files, 1):
        print(f"   {i}. {file}")
    return csv_files


# Loading the main dataset whereby I am going to give priorities the csv files present in the working folder
def load_main_dataset(csv_files):
    main_files_priority = [
        'country_wise_latest.csv',
        'covid_19_clean_complete.csv',
        'day_wise.csv',
        'full_grouped.csv',
        'usa_county_wise.csv',
        'worldometer_data.csv'
    ]
    for priority_file in main_files_priority:
        for csv_file in csv_files:
            if priority_file in csv_file.lower():
                print(f" Loading main dataset: {csv_file}")
                try:
                    df = pd.read_csv(csv_file)
                    print(f" Successfully loaded {len(df):,} rows, {len(df.columns)} columns")
                    return df, csv_file
                except Exception as e:
                    print(f" Error loading {csv_file}: {e}")
    
    # If the priority CSV files are not loaded, I am going to check for the largest CSV files from the working folder as well
    print(" No standard main dataset found. Using largest CSV file...")
    largest_file = max(csv_files, key=lambda x: os.path.getsize(x))
    print(f" Loading: {largest_file}")
    df = pd.read_csv(largest_file)
    return df, largest_file

# Exploring the dataset
def explore_dataset(df, filename):
    print(f"\n DATASET EXPLORATION: {filename}")
    print("=" * 50)
    print(f" Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    print(f" Date range columns: {[col for col in df.columns if 'date' in col.lower()]}")
    print(f" Location columns: {[col for col in df.columns if 'country' in col.lower() or 'province' in col.lower() or 'state' in col.lower()]}")
    print(f" Metric columns: {[col for col in df.columns if 'case' in col.lower() or 'death' in col.lower() or 'confirm' in col.lower() or 'recover' in col.lower()]}")
    print("\n First 3 rows:")
    print(df.head(3).to_string())
    print("\n Column details:")
    for col in df.columns:
        unique_vals = df[col].nunique()
        null_count = df[col].isnull().sum()
        print(f"   {col}: {df[col].dtype} | {unique_vals} unique | {null_count} nulls")


# Cleaning the data
def clean_and_prepare_data(df):
    print("\n CLEANING AND PREPARING DATA")
    print("=" * 50)
    df_clean = df.copy()

    # Identify date column
    date_col = None
    for col in df_clean.columns:
        if 'date' in col.lower():
            date_col = col
            break
    if date_col:
        try:
            df_clean['date'] = pd.to_datetime(df_clean[date_col])
            print(f" Identified date column: {date_col}")
        except Exception as e:
            print(f" Could not convert {date_col} to datetime: {e}")
    else:
        print(" No date column found")

    # Standardize column names (main metrics only)
    column_mapping = {}
    for col in df_clean.columns:
        col_lower = col.lower()
        if 'country' in col_lower or 'location' in col_lower:
            column_mapping[col] = 'country'
        elif col_lower == 'confirmed':
            column_mapping[col] = 'total_cases'
        elif col_lower == 'deaths':
            column_mapping[col] = 'total_deaths'
        elif col_lower == 'recovered':
            column_mapping[col] = 'total_recovered'
        elif col_lower == 'vaccinations':
            column_mapping[col] = 'total_vaccinations'
        elif col_lower == 'population':
            column_mapping[col] = 'population'
        elif col_lower == 'iso_code':
            column_mapping[col] = 'iso_code'
    df_clean.rename(columns=column_mapping, inplace=True)
    # Removing duplicate columns
    df_clean = df_clean.loc[:, ~df_clean.columns.duplicated()]
    # Fixing duplicate columns after renaming
    for col in ['total_cases', 'total_deaths', 'total_recovered', 'total_vaccinations']:
        if col in df_clean.columns and isinstance(df_clean[col], pd.DataFrame):
            print(f"! Duplicate column detected for {col}. Using the first occurrence.")
            df_clean[col] = df_clean[col].iloc[:, 0]
    # Calculating death rate if the appropriate data for death calculation is present
    if ('total_cases' in df_clean.columns and 'total_deaths' in df_clean.columns and
        isinstance(df_clean['total_cases'], pd.Series) and isinstance(df_clean['total_deaths'], pd.Series)):
        df_clean['death_rate'] = np.where(
            df_clean['total_cases'] > 0,
            df_clean['total_deaths'] / df_clean['total_cases'],
            0
        )
        df_clean['death_rate'] = df_clean['death_rate'].replace([np.inf, -np.inf], 0).fillna(0)
        print(" Calculated death rates")
    else:
        print(" Could not calculate death rates - required columns not found or are multi-column")
    print(" Data cleaning complete")
    return df_clean

# Performing data analysis
def perform_analysis(df):
    print("\n PERFORMING ANALYSIS")
    print("=" * 50)
    os.makedirs('analysis_results', exist_ok=True)
    print("Columns available for analysis:", df.columns.tolist())
    # Line chart: Cases over time, therefore this block inclusively checks for the appropriate columns or data to be used for plotting cases over time by specific dataset
    if 'date' in df.columns and 'total_cases' in df.columns and isinstance(df['total_cases'], pd.Series):
        plt.figure(figsize=(14, 8))
        if 'country' in df.columns:
            try:
                latest_data = df.sort_values('date').groupby('country').last().reset_index()
                top_countries = latest_data.nlargest(5, 'total_cases')['country'].tolist()
                for country in top_countries:
                    country_data = df[df['country'] == country]
                    plt.plot(country_data['date'], country_data['total_cases'], label=country, linewidth=2)
            
            # Handling exception errors
            except Exception as e:
                print(f" Error in plotting cases over time by country: {e}")
                daily_cases = df.groupby('date')['total_cases'].sum().reset_index()
                plt.plot(daily_cases['date'], daily_cases['total_cases'], label='Global Total', linewidth=2)
        else:
            daily_cases = df.groupby('date')['total_cases'].sum().reset_index()
            plt.plot(daily_cases['date'], daily_cases['total_cases'], label='Global Total', linewidth=2)
        plt.title('COVID-19 Total Cases Over Time', fontsize=16, fontweight='bold')
        plt.xlabel('Date')
        plt.ylabel('Total Cases')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('analysis_results/total_cases_trend.png', dpi=300, bbox_inches='tight')
        plt.close()
        print(" Saved total cases trend chart")
    else:
        print(" Skipping cases over time chart: 'date' or 'total_cases' column missing.")
    # Line chart: Deaths over time
    if 'date' in df.columns and 'total_deaths' in df.columns and isinstance(df['total_deaths'], pd.Series):
        plt.figure(figsize=(14, 8))
        if 'country' in df.columns:
            latest_data = df.sort_values('date').groupby('country').last().reset_index()
            top_countries = latest_data.nlargest(5, 'total_deaths')['country'].tolist()
            for country in top_countries:
                country_data = df[df['country'] == country]
                plt.plot(country_data['date'], country_data['total_deaths'], label=country, linewidth=2)
        else:
            daily_deaths = df.groupby('date')['total_deaths'].sum().reset_index()
            plt.plot(daily_deaths['date'], daily_deaths['total_deaths'], label='Global Total', linewidth=2)
        plt.title('COVID-19 Total Deaths Over Time', fontsize=16, fontweight='bold')
        plt.xlabel('Date')
        plt.ylabel('Total Deaths')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('analysis_results/total_deaths_trend.png', dpi=300, bbox_inches='tight')
        plt.close()
        print(" Saved total deaths trend chart")
    else:
        print(" Skipping deaths over time chart: 'date' or 'total_deaths' column missing.")
    # Bar chart: Top countries by total cases
    #The block checks for appropriate data availablity to create the bar chart
    if 'country' in df.columns and 'total_cases' in df.columns and isinstance(df['total_cases'], pd.Series):
        latest_data = df.copy()
        if 'date' in df.columns:
            latest_data = df.sort_values('date').groupby('country').last().reset_index()
        top_10 = latest_data.nlargest(10, 'total_cases')[['country', 'total_cases']]
        plt.figure(figsize=(12, 8))
        plt.bar(top_10['country'], top_10['total_cases'])
        plt.title('Top 10 Countries by Total Cases')
        plt.xlabel('Country')
        plt.ylabel('Total Cases')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('analysis_results/top_countries_barchart.png')
        plt.close()
        print(" Saved top countries bar chart")
    else:
        print(" Skipping bar chart: 'country' or 'total_cases' column missing.")
    # Heatmap: Correlation analysis
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 1:
        plt.figure(figsize=(10, 8))
        corr = df[numeric_cols].corr()
        sns.heatmap(corr, annot=True, cmap='coolwarm')
        plt.title('Correlation Heatmap')
        plt.tight_layout()
        plt.savefig('analysis_results/correlation_heatmap.png')
        plt.close()
        print(" Saved correlation heatmap")
    else:
        print(" Skipping heatmap: Not enough numeric columns.")
    # Vaccination progress
    if ('total_vaccinations' in df.columns and 'population' in df.columns and
        'country' in df.columns and 'date' in df.columns and
        isinstance(df['total_vaccinations'], pd.Series)):
        latest_data = df.sort_values('date').groupby('country').last().reset_index()
        top_vax_countries = latest_data.nlargest(5, 'total_vaccinations')['country'].tolist()
        plt.figure(figsize=(14, 8))
        for country in top_vax_countries:
            country_data = df[df['country'] == country]
            plt.plot(country_data['date'], country_data['total_vaccinations'], label=country)
        plt.title('Cumulative Vaccinations Over Time')
        plt.xlabel('Date')
        plt.ylabel('Total Vaccinations')
        plt.legend()
        plt.tight_layout()
        plt.savefig('analysis_results/vaccination_progress.png')
        plt.close()
        print(" Saved vaccination progress chart")
        # Pie chart
        latest = df.sort_values('date').groupby('country').last().reset_index()
        latest['%_vaccinated'] = (latest['total_vaccinations'] / latest['population'] * 100).clip(upper=100)
        top_pie = latest.nlargest(5, '%_vaccinated')
        plt.figure(figsize=(8, 8))
        plt.pie(top_pie['%_vaccinated'], labels=top_pie['country'], autopct='%1.1f%%')
        plt.title('Top 5 Countries: % Vaccinated')
        plt.tight_layout()
        plt.savefig('analysis_results/vaccinated_pie_chart.png')
        plt.close()
        print(" Saved vaccinated population pie chart")
    else:
        print(" Skipping vaccination charts: Required columns missing.")

def plot_choropleth(df):
    if 'iso_code' in df.columns and 'total_cases' in df.columns and 'date' in df.columns:
        latest = df.sort_values('date').groupby('iso_code').last().reset_index()
        fig = px.choropleth(
            latest,
            locations='iso_code',
            color='total_cases',
            hover_name='country' if 'country' in latest.columns else None,
            color_continuous_scale='Reds',
            title='COVID-19 Cases by Country'
        )
        try:
            fig.write_image('analysis_results/cases_choropleth.png')
            print(" Saved choropleth map")
        except Exception as e:
            print(f" Could not save choropleth map: {e}\nInstall 'kaleido' with 'pip install kaleido'")
    else:
        print(" Skipping choropleth map: Required columns missing.") # If required data or column is missing for 

# Report generation for every instance of the task.        
def generate_report(df, original_filename):
    print("\n GENERATING REPORT")
    print("=" * 50)
    report_content = f"""
COVID-19 ANALYSIS REPORT
_________________________

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Original dataset: {original_filename}

DATASET OVERVIEW
----------------
- Total records: {len(df):,}
- Total columns: {len(df.columns)}
- Date range: {df['date'].min() if 'date' in df.columns else 'N/A'} to {df['date'].max() if 'date' in df.columns else 'N/A'}
- Countries/regions: {df['country'].nunique() if 'country' in df.columns else 'N/A'}

COLUMNS ANALYZED
----------------
"""
    for col in df.columns:
        null_count = df[col].isnull().sum()
        unique_count = df[col].nunique()
        report_content += f"- {col}: {df.dtypes[col]} | {unique_count} unique values | {null_count} nulls\n"
    report_content += "\nINSIGHTS & SUMMARY\n------------------\n"
    report_content += "- Top affected countries: {}\n".format(
        ', '.join(df.nlargest(5, 'total_cases')['country']) if 'country' in df.columns and 'total_cases' in df.columns else 'N/A'
    )
    if 'total_deaths' in df.columns and 'total_cases' in df.columns:
        death_rate = (df['total_deaths'].sum() / df['total_cases'].sum()) * 100
        report_content += f"- Global death rate: {death_rate:.2f}%\n"
    else:
        report_content += "- Global death rate: N/A\n"
    if 'total_vaccinations' in df.columns and 'population' in df.columns:
        vax_rate = (df['total_vaccinations'].sum() / df['population'].sum()) * 100
        report_content += f"- Global vaccination rate: {vax_rate:.2f}%\n"
    else:
        report_content += "- Global vaccination rate: N/A\n"
    with open('analysis_results/analysis_report.txt', 'w') as f:
        f.write(report_content)
    print(" Analysis report generated")
    

def find_csv_for_line_chart(csv_files, priority_files):
    """
    Returns the first CSV file (by priority) that contains the necessary columns for a line chart Since there are more datasets in my working folder.
    """
    required_columns = ['date', 'Confirmed', 'Deaths']
    for priority_file in priority_files:
        for csv_file in csv_files:
            if priority_file in csv_file.lower():
                try:
                    df = pd.read_csv(csv_file)
                    # Checking for required columns since not all CSV files contain appropriate data for creating a line chart
                    df_cols = [col.lower() for col in df.columns]
                    if all(any(req.lower() in col for col in df_cols) for req in required_columns):
                        print(f" Using {csv_file} for line chart (has required columns: {required_columns})")
                        return df, csv_file
                    else:
                        print(f" {csv_file} does not have required columns for line chart.")
                except Exception as e:
                    print(f" Error loading {csv_file}: {e}")
    print(" No CSV file found with required columns for line chart.")
    return None, None


def plot_line_chart_from_csv(df, csv_file):
    """
    Plots line charts for cases and deaths over time from the given DataFrame.
    """
    # Standardize column names for easier access
    df = df.copy()
    col_map = {}
    for col in df.columns:
        if 'date' in col.lower():
            col_map[col] = 'date'
        elif 'confirm' in col.lower():
            col_map[col] = 'total_cases'
        elif 'death' in col.lower():
            col_map[col] = 'total_deaths'
    df.rename(columns=col_map, inplace=True)
    # Convert date column
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
    else:
        print(" No 'date' column found after renaming.")
        return
    # Plot cases over time
    if 'total_cases' in df.columns:
        plt.figure(figsize=(12, 6))
        plt.plot(df['date'], df['total_cases'], label='Total Cases', color='blue')
        plt.title(f'COVID-19 Total Cases Over Time\n({csv_file})')
        plt.xlabel('Date')
        plt.ylabel('Total Cases')
        plt.legend()
        plt.tight_layout()
        plt.savefig('analysis_results/line_chart_cases.png')
        plt.close()
        print(" Saved line chart for cases over time.")
    else:
        print(" No 'total_cases' column found for line chart.")
    # Plot deaths over time
    if 'total_deaths' in df.columns:
        plt.figure(figsize=(12, 6))
        plt.plot(df['date'], df['total_deaths'], label='Total Deaths', color='red')
        plt.title(f'COVID-19 Total Deaths Over Time\n({csv_file})')
        plt.xlabel('Date')
        plt.ylabel('Total Deaths')
        plt.legend()
        plt.tight_layout()
        plt.savefig('analysis_results/line_chart_deaths.png')
        plt.close()
        print(" Saved line chart for deaths over time.")
    else:
        print(" No 'total_deaths' column found for line chart.")

# The main function 
def main():
    print(" COVID-19 Data Analysis - Downloaded Dataset from: https://github.com/CSSEGISandData/COVID-19")
    print("=" * 60)
    print("  COMPLETE - Data analysis with comprehensive report for the Covid 19 trends.")
    print("=" * 60)
    csv_files = discover_csv_files()
    if not csv_files:
        return
    priority_files = [
        'covid_19_clean_complete.csv',
        'day_wise.csv',
        'full_grouped.csv',
        'country_wise_latest.csv',
        'usa_county_wise.csv',
        'worldometer_data.csv'
    ]
    # Find best CSV for line chart
    df_line, csv_file_line = find_csv_for_line_chart(csv_files, priority_files)
    if df_line is not None:
        plot_line_chart_from_csv(df_line, csv_file_line)
    else:
        print(" Could not generate line chart: No suitable CSV file found.")
    df, filename = load_main_dataset(csv_files)
    explore_dataset(df, filename)
    df_clean = clean_and_prepare_data(df)
    perform_analysis(df_clean)
    generate_report(df_clean, filename)
    plot_choropleth(df_clean)
    print(f"\n ANALYSIS COMPLETE!")
    print("=" * 60)
    print(" Check the 'analysis_results' folder for:")
    print("   - Visualizations (PNG files)")
    print("   - Data exports (CSV files)")
    print("   - Comprehensive report (TXT file)")
    print(f"\n Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()