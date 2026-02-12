"""
Employee Survey Analysis and Report Generator
Generates beautiful Excel reports from employee survey data
"""

import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, Fill, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.utils import get_column_letter
import os

# Read the CSV file
df = pd.read_csv("Employee Survey - Sheet1.csv")

# Clean up column names
df.columns = df.columns.str.strip()

# Define score columns (English)
score_columns_en = [
    "Score_Work Environment",
    "Score_Communication & Management",
    "Score_Job Satisfaction & Engagement",
    "Score_Recognition & Career Growth",
    "Score_Compensation & Benefits",
    "Score_Teamwork",
    "Score_Work Life Balance",
    "Score_Well-Being",
    "Score_Department Support",
    "Score_Overall",
]

# Define score columns (Arabic) for ar responses
score_columns_ar = [
    "Score_بيئة العمل",
    "Score_التواصل والإدارة",
    "Score_الرضا الوظيفي والولاء",
    "Score_التقدير والتطور",
    "Score_الرواتب والمزايا",
    "Score_العمل الجماعي",
    "Score_التوازن الوظيفي",
    "Score_الصحة النفسية",
    "Score_دعم الأقسام",
    "Score_الرضا العام",
]

# Map Arabic to English for consistency
score_mapping = dict(zip(score_columns_ar, score_columns_en))

# Create a unified score dataframe
for ar_col, en_col in score_mapping.items():
    if ar_col in df.columns and en_col in df.columns:
        df[en_col] = df[en_col].fillna(df[ar_col])

# Clean score columns
for col in score_columns_en:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Create workbook
wb = Workbook()

# ============== STYLES ==============
header_font = Font(name="Calibri", size=12, bold=True, color="FFFFFF")
header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
title_font = Font(name="Calibri", size=16, bold=True, color="1F4E79")
subtitle_font = Font(name="Calibri", size=12, bold=True, color="2E75B6")
cell_font = Font(name="Calibri", size=11)
number_font = Font(name="Calibri", size=11)
thin_border = Border(
    left=Side(style="thin", color="D9D9D9"),
    right=Side(style="thin", color="D9D9D9"),
    top=Side(style="thin", color="D9D9D9"),
    bottom=Side(style="thin", color="D9D9D9"),
)
center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)


# Color scales for satisfaction
def get_satisfaction_color(value):
    """Return color based on satisfaction score (1-5 scale)"""
    if pd.isna(value):
        return PatternFill()
    if value >= 4:
        return PatternFill(
            start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"
        )  # Green
    elif value >= 3:
        return PatternFill(
            start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"
        )  # Yellow
    else:
        return PatternFill(
            start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
        )  # Red


def get_percentage_color(value):
    """Return color based on percentage (0-100 scale)"""
    if pd.isna(value):
        return PatternFill()
    if value >= 75:
        return PatternFill(
            start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"
        )  # Green
    elif value >= 50:
        return PatternFill(
            start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"
        )  # Yellow
    else:
        return PatternFill(
            start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
        )  # Red


# ============== SHEET 1: Executive Summary ==============
ws1 = wb.active
ws1.title = "Executive Summary"

# Title
ws1.merge_cells("A1:F1")
ws1["A1"] = "📊 Employee Satisfaction Survey Report"
ws1["A1"].font = Font(name="Calibri", size=20, bold=True, color="1F4E79")
ws1["A1"].alignment = center_align

ws1.merge_cells("A2:F2")
ws1["A2"] = f"Report Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}"
ws1["A2"].font = Font(name="Calibri", size=11, italic=True, color="666666")
ws1["A2"].alignment = center_align

# Key Metrics
ws1["A4"] = "🎯 Key Metrics"
ws1["A4"].font = title_font

total_responses = len(df)
avg_satisfaction = df["Overall_Satisfaction_%"].mean()
high_satisfaction = len(df[df["Overall_Satisfaction_%"] >= 75])
low_satisfaction = len(df[df["Overall_Satisfaction_%"] < 50])

metrics = [
    ("Total Responses", total_responses, ""),
    ("Average Satisfaction", f"{avg_satisfaction:.1f}%", ""),
    (
        "High Satisfaction (≥75%)",
        high_satisfaction,
        f"({high_satisfaction / total_responses * 100:.1f}%)",
    ),
    (
        "Low Satisfaction (<50%)",
        low_satisfaction,
        f"({low_satisfaction / total_responses * 100:.1f}%)",
    ),
    ("Departments Covered", df["Department"].nunique(), ""),
]

for i, (metric, value, pct) in enumerate(metrics, start=5):
    ws1[f"A{i}"] = metric
    ws1[f"A{i}"].font = cell_font
    ws1[f"B{i}"] = value
    ws1[f"B{i}"].font = Font(name="Calibri", size=12, bold=True)
    ws1[f"B{i}"].alignment = center_align
    ws1[f"C{i}"] = pct
    ws1[f"C{i}"].font = cell_font

# Category Scores Summary
ws1["A11"] = "📈 Category Average Scores (1-5 Scale)"
ws1["A11"].font = title_font

row = 12
ws1["A12"] = "Category"
ws1["B12"] = "Average Score"
ws1["C12"] = "Status"
for col in ["A", "B", "C"]:
    ws1[f"{col}12"].font = header_font
    ws1[f"{col}12"].fill = header_fill
    ws1[f"{col}12"].alignment = center_align

row = 13
for col in score_columns_en:
    if col in df.columns:
        clean_name = col.replace("Score_", "")
        avg_score = df[col].mean()
        status = (
            "🟢 Good"
            if avg_score >= 4
            else ("🟡 Moderate" if avg_score >= 3 else "🔴 Needs Attention")
        )

        ws1[f"A{row}"] = clean_name
        ws1[f"A{row}"].font = cell_font
        ws1[f"A{row}"].border = thin_border

        ws1[f"B{row}"] = round(avg_score, 2) if not pd.isna(avg_score) else "N/A"
        ws1[f"B{row}"].font = number_font
        ws1[f"B{row}"].alignment = center_align
        ws1[f"B{row}"].border = thin_border
        ws1[f"B{row}"].fill = get_satisfaction_color(avg_score)

        ws1[f"C{row}"] = status
        ws1[f"C{row}"].font = cell_font
        ws1[f"C{row}"].alignment = center_align
        ws1[f"C{row}"].border = thin_border

        row += 1

# Adjust column widths
ws1.column_dimensions["A"].width = 35
ws1.column_dimensions["B"].width = 18
ws1.column_dimensions["C"].width = 20

# ============== SHEET 2: Department Analysis ==============
ws2 = wb.create_sheet("Department Analysis")

ws2.merge_cells("A1:K1")
ws2["A1"] = "🏢 Department-wise Analysis"
ws2["A1"].font = title_font
ws2["A1"].alignment = center_align

# Group by department
dept_analysis = (
    df.groupby("Department")
    .agg(
        {
            "Overall_Satisfaction_%": ["count", "mean", "min", "max"],
            **{col: "mean" for col in score_columns_en if col in df.columns},
        }
    )
    .round(2)
)

# Flatten column names
dept_analysis.columns = ["_".join(col).strip() for col in dept_analysis.columns.values]
dept_analysis = dept_analysis.reset_index()

# Headers
headers = ["Department", "Responses", "Avg Satisfaction %", "Min %", "Max %"] + [
    col.replace("Score_", "").replace("_mean", "")
    for col in score_columns_en
    if col in df.columns
]

for col_idx, header in enumerate(headers, start=1):
    cell = ws2.cell(row=3, column=col_idx, value=header)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = center_align
    cell.border = thin_border

# Data
for row_idx, row_data in enumerate(dept_analysis.values, start=4):
    for col_idx, value in enumerate(row_data, start=1):
        cell = ws2.cell(row=row_idx, column=col_idx, value=value)
        cell.font = cell_font
        cell.alignment = center_align
        cell.border = thin_border

        # Apply color formatting for score columns
        if col_idx == 3:  # Avg Satisfaction %
            cell.fill = get_percentage_color(value)
        elif col_idx > 5:  # Score columns
            cell.fill = get_satisfaction_color(value)

# Adjust column widths
for i in range(1, len(headers) + 1):
    ws2.column_dimensions[get_column_letter(i)].width = 18

# ============== SHEET 3: Individual Responses ==============
ws3 = wb.create_sheet("Individual Responses")

ws3.merge_cells("A1:L1")
ws3["A1"] = "👤 Individual Employee Responses"
ws3["A1"].font = title_font
ws3["A1"].alignment = center_align

# Select relevant columns for individual responses
individual_cols = [
    "Timestamp",
    "Language",
    "Department",
    "Position",
    "Overall_Satisfaction_%",
] + [col for col in score_columns_en if col in df.columns]

individual_df = df[individual_cols].copy()
individual_df.columns = ["Date", "Language", "Department", "Position", "Overall %"] + [
    col.replace("Score_", "") for col in score_columns_en if col in df.columns
]

# Headers
for col_idx, header in enumerate(individual_df.columns, start=1):
    cell = ws3.cell(row=3, column=col_idx, value=header)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = center_align
    cell.border = thin_border

# Data
for row_idx, row_data in enumerate(individual_df.values, start=4):
    for col_idx, value in enumerate(row_data, start=1):
        cell = ws3.cell(row=row_idx, column=col_idx, value=value)
        cell.font = cell_font
        cell.alignment = center_align if col_idx > 4 else left_align
        cell.border = thin_border

        # Apply color formatting
        if col_idx == 5:  # Overall %
            cell.fill = get_percentage_color(value)
        elif col_idx > 5:  # Score columns
            cell.fill = get_satisfaction_color(value)

# Adjust column widths
column_widths = [20, 10, 25, 25, 12] + [15] * 10
for i, width in enumerate(column_widths, start=1):
    ws3.column_dimensions[get_column_letter(i)].width = width

# ============== SHEET 4: Category Breakdown ==============
ws4 = wb.create_sheet("Category Breakdown")

ws4.merge_cells("A1:G1")
ws4["A1"] = "📊 Score Distribution by Category"
ws4["A1"].font = title_font
ws4["A1"].alignment = center_align

# For each category, show distribution of scores
row = 3
for col in score_columns_en:
    if col in df.columns:
        clean_name = col.replace("Score_", "")
        ws4[f"A{row}"] = clean_name
        ws4[f"A{row}"].font = subtitle_font

        row += 1

        # Distribution counts
        score_counts = df[col].value_counts().sort_index()

        ws4[f"A{row}"] = "Score"
        ws4[f"B{row}"] = "Count"
        ws4[f"C{row}"] = "Percentage"
        ws4[f"D{row}"] = "Average"
        ws4[f"E{row}"] = "Min"
        ws4[f"F{row}"] = "Max"

        for c in ["A", "B", "C", "D", "E", "F"]:
            ws4[f"{c}{row}"].font = header_font
            ws4[f"{c}{row}"].fill = header_fill
            ws4[f"{c}{row}"].alignment = center_align

        row += 1

        # Stats
        valid_data = df[col].dropna()
        avg_val = valid_data.mean() if len(valid_data) > 0 else 0
        min_val = valid_data.min() if len(valid_data) > 0 else 0
        max_val = valid_data.max() if len(valid_data) > 0 else 0

        for score, count in score_counts.items():
            if not pd.isna(score):
                pct = (count / len(valid_data) * 100) if len(valid_data) > 0 else 0
                ws4.cell(row=row, column=1, value=round(score, 1)).border = thin_border
                ws4.cell(row=row, column=2, value=count).border = thin_border
                ws4.cell(row=row, column=3, value=f"{pct:.1f}%").border = thin_border
                row += 1

        # Summary row
        ws4.cell(
            row=row - len(score_counts), column=4, value=round(avg_val, 2)
        ).border = thin_border
        ws4.cell(
            row=row - len(score_counts), column=5, value=round(min_val, 2)
        ).border = thin_border
        ws4.cell(
            row=row - len(score_counts), column=6, value=round(max_val, 2)
        ).border = thin_border

        row += 2

# Adjust column widths
for i in range(1, 7):
    ws4.column_dimensions[get_column_letter(i)].width = 15

# ============== SHEET 5: Open Feedback ==============
ws5 = wb.create_sheet("Open Feedback")

ws5.merge_cells("A1:E1")
ws5["A1"] = "💬 Open Feedback Comments"
ws5["A1"].font = title_font
ws5["A1"].alignment = center_align

# Get feedback columns
feedback_cols = ["Question text_10-0", "Question text_10-1", "Question text_10-2"]
feedback_headers = [
    "Department",
    "Position",
    "What Do You Like?",
    "What Should Improve?",
    "Additional Comments",
]

for col_idx, header in enumerate(feedback_headers, start=1):
    cell = ws5.cell(row=3, column=col_idx, value=header)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = center_align
    cell.border = thin_border

# Filter rows with feedback
feedback_df = df[["Department", "Position"] + feedback_cols].copy()
feedback_df = feedback_df.dropna(subset=feedback_cols, how="all")

row = 4
for _, row_data in feedback_df.iterrows():
    ws5.cell(row=row, column=1, value=row_data["Department"]).border = thin_border
    ws5.cell(row=row, column=2, value=row_data["Position"]).border = thin_border
    ws5.cell(
        row=row,
        column=3,
        value=str(row_data["Question text_10-0"])
        if pd.notna(row_data["Question text_10-0"])
        else "",
    ).border = thin_border
    ws5.cell(
        row=row,
        column=4,
        value=str(row_data["Question text_10-1"])
        if pd.notna(row_data["Question text_10-1"])
        else "",
    ).border = thin_border
    ws5.cell(
        row=row,
        column=5,
        value=str(row_data["Question text_10-2"])
        if pd.notna(row_data["Question text_10-2"])
        else "",
    ).border = thin_border

    for col in range(1, 6):
        ws5.cell(row=row, column=col).font = cell_font
        ws5.cell(row=row, column=col).alignment = left_align

    row += 1

# Adjust column widths
ws5.column_dimensions["A"].width = 20
ws5.column_dimensions["B"].width = 20
ws5.column_dimensions["C"].width = 50
ws5.column_dimensions["D"].width = 50
ws5.column_dimensions["E"].width = 50

# Set row heights for feedback
for r in range(4, row):
    ws5.row_dimensions[r].height = 60

# ============== SHEET 6: Satisfaction Trends ==============
ws6 = wb.create_sheet("Satisfaction Overview")

ws6.merge_cells("A1:D1")
ws6["A1"] = "📈 Satisfaction Level Distribution"
ws6["A1"].font = title_font
ws6["A1"].alignment = center_align


# Categorize satisfaction levels
def categorize_satisfaction(pct):
    if pd.isna(pct):
        return "Unknown"
    if pct >= 80:
        return "Very Satisfied (80-100%)"
    elif pct >= 60:
        return "Satisfied (60-79%)"
    elif pct >= 40:
        return "Neutral (40-59%)"
    else:
        return "Dissatisfied (<40%)"


df["Satisfaction_Level"] = df["Overall_Satisfaction_%"].apply(categorize_satisfaction)
satisfaction_dist = df["Satisfaction_Level"].value_counts()

headers = ["Satisfaction Level", "Count", "Percentage"]
for col_idx, header in enumerate(headers, start=1):
    cell = ws6.cell(row=3, column=col_idx, value=header)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = center_align
    cell.border = thin_border

row = 4
colors = {
    "Very Satisfied (80-100%)": "C6EFCE",
    "Satisfied (60-79%)": "D4EDDA",
    "Neutral (40-59%)": "FFEB9C",
    "Dissatisfied (<40%)": "FFC7CE",
}

for level, count in satisfaction_dist.items():
    pct = count / len(df) * 100

    cell1 = ws6.cell(row=row, column=1, value=level)
    cell1.font = cell_font
    cell1.border = thin_border
    cell1.fill = PatternFill(
        start_color=colors.get(level, "FFFFFF"),
        end_color=colors.get(level, "FFFFFF"),
        fill_type="solid",
    )

    cell2 = ws6.cell(row=row, column=2, value=count)
    cell2.font = number_font
    cell2.alignment = center_align
    cell2.border = thin_border

    cell3 = ws6.cell(row=row, column=3, value=f"{pct:.1f}%")
    cell3.font = number_font
    cell3.alignment = center_align
    cell3.border = thin_border

    row += 1

# Adjust column widths
ws6.column_dimensions["A"].width = 30
ws6.column_dimensions["B"].width = 12
ws6.column_dimensions["C"].width = 12

# ============== SAVE THE WORKBOOK ==============
output_file = "Employee_Survey_Report.xlsx"
wb.save(output_file)
print(f"✅ Report generated successfully: {output_file}")
print(f"📊 Total responses analyzed: {total_responses}")
print(f"📈 Average satisfaction: {avg_satisfaction:.1f}%")
print(f"🏢 Departments covered: {df['Department'].nunique()}")
print("\n📋 Sheets created:")
print("   1. Executive Summary - Key metrics and category scores")
print("   2. Department Analysis - Breakdown by department")
print("   3. Individual Responses - All employee responses")
print("   4. Category Breakdown - Score distribution per category")
print("   5. Open Feedback - Employee comments and suggestions")
print("   6. Satisfaction Overview - Distribution of satisfaction levels")
