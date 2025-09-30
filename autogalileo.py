# autogalileo.py
# AutoGalileo v8.1: Custom dataset + Multi-pair analysis + Executive PDF with Esther as author

import os
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from scipy.stats import pearsonr
from transformers import pipeline
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

# ------------------------
# Step 1: Load dataset (CSV or fallback to Iris)
# ------------------------
dataset_file = "your_data.csv"  # replace with your CSV

if os.path.exists(dataset_file):
    df = pd.read_csv(dataset_file)
    dataset_name = dataset_file
else:
    from sklearn.datasets import load_iris
    iris = load_iris()
    df = pd.DataFrame(data=iris.data, columns=iris.feature_names)
    dataset_name = "Iris (default)"

print("Dataset preview:")
print(df.head())

# ------------------------
# Step 2: AI Hypothesis Generator
# ------------------------
generator = pipeline("text-generation", model="distilgpt2")

prompt = f"""
You are a scientific assistant. 
Here is a dataset with the following columns: {', '.join(df.columns)}.
Propose 3 testable scientific hypotheses about possible relationships between these variables.
Keep them simple, clear, and testable with correlation or regression.
"""

response = generator(prompt, max_length=150, num_return_sequences=1)
hypotheses_text = response[0]["generated_text"]

print("\nGenerated Hypotheses (local model):")
print(hypotheses_text)

# ------------------------
# Step 3: Multi-pair analysis
# ------------------------
results = []
plots = []

numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns.tolist()

for i, col1 in enumerate(numeric_cols):
    for j, col2 in enumerate(numeric_cols):
        if i < j:
            x = df[col1]
            y = df[col2]

            # Correlation & p-value
            corr, p_val = pearsonr(x, y)

            # Regression
            model = LinearRegression()
            model.fit(x.values.reshape(-1, 1), y)
            slope = model.coef_[0]
            intercept = model.intercept_
            r2 = model.score(x.values.reshape(-1, 1), y)

            results.append((col1, col2, corr, p_val, slope, intercept, r2))

            # Save scatter plot
            plot_file = f"plot_{col1.replace(' ', '_')}_{col2.replace(' ', '_')}.png"
            plt.scatter(x, y, label="Data points")
            y_pred = model.predict(x.values.reshape(-1, 1))
            plt.plot(x, y_pred, color="red", label="Regression line")
            plt.xlabel(col1)
            plt.ylabel(col2)
            plt.title(f"{col1} vs {col2}")
            plt.legend()
            plt.savefig(plot_file)
            plt.close()
            plots.append(plot_file)

# ------------------------
# Step 4: Summary stats
# ------------------------
summary_stats = df.describe().round(2)

# ------------------------
# Step 5: Build PDF Report
# ------------------------
pdf_filename = "report.pdf"
doc = SimpleDocTemplate(pdf_filename, pagesize=letter)
styles = getSampleStyleSheet()
story = []

# --- Cover Page ---
story.append(Paragraph("<b><font size=22 color='#003366'>AutoGalileo Report</font></b>", styles["Title"]))
story.append(Spacer(1, 40))
story.append(Paragraph(f"<b>Dataset:</b> {dataset_name}", styles["Normal"]))
story.append(Paragraph(f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
story.append(Paragraph("<b>Author:</b> Esther", styles["Normal"]))  # <-- your name here
story.append(Spacer(1, 200))
story.append(Paragraph("<i>Generated automatically by AutoGalileo.</i>", styles["Normal"]))
story.append(PageBreak())

# --- Dataset Preview ---
story.append(Paragraph("<b><font size=16 color='#006400'>Dataset Preview</font></b>", styles["Heading2"]))
data_preview = [df.columns.tolist()] + df.head().values.tolist()
table = Table(data_preview)
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
]))
story.append(table)
story.append(Spacer(1, 20))

# --- Summary Stats ---
story.append(Paragraph("<b><font size=16 color='#006400'>Summary Statistics</font></b>", styles["Heading2"]))
summary_data = [summary_stats.columns.tolist()] + summary_stats.values.tolist()
summary_table = Table(summary_data)
summary_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
]))
story.append(summary_table)
story.append(Spacer(1, 20))

# --- Hypotheses ---
story.append(Paragraph("<b><font size=16 color='#006400'>Generated Hypotheses</font></b>", styles["Heading2"]))
story.append(Spacer(1, 10))
story.append(Paragraph(hypotheses_text, styles["Normal"]))
story.append(PageBreak())

# --- Correlation & Regression Results ---
story.append(Paragraph("<b><font size=16 color='#006400'>Correlation & Regression Results</font></b>", styles["Heading2"]))
results_data = [["Column 1", "Column 2", "Corr", "p-value", "Slope", "Intercept", "R²"]] + [
    [col1, col2, f"{corr:.2f}", f"{p:.4f}", f"{slope:.2f}", f"{intercept:.2f}", f"{r2:.2f}"]
    for col1, col2, corr, p, slope, intercept, r2 in results
]
results_table = Table(results_data)
results_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
]))
story.append(results_table)
story.append(PageBreak())

# --- Scatter Plots ---
story.append(Paragraph("<b><font size=16 color='#006400'>Scatter Plots with Regression</font></b>", styles["Heading2"]))
for plot in plots:
    story.append(Image(plot, width=400, height=300))
    story.append(Spacer(1, 20))

# Footer with your name
story.append(Paragraph("<font size=8 color='grey'>Generated automatically by AutoGalileo for Esther.</font>", styles["Normal"]))

# Build PDF
doc.build(story)
print(f"✅ Executive-style PDF report saved as '{pdf_filename}'")
