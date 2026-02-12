import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# 1. الإعدادات والتحميل
sns.set_theme(style="whitegrid")
file_path = "Employee Survey.xlsx"
output_excel = "Survey_Summary_Report.xlsx"

if not os.path.exists(file_path):
    print(f"Error: {file_path} not found!")
    exit()

df = pd.read_excel(file_path)

# تنظيف أسماء الأعمدة (نشيل أي مسافات أو سطور جديدة)
df.columns = [c.strip().replace("\n", " ") for c in df.columns]

print("📊 Starting Report Generation...")

# 2. تحليل البيانات (Aggregation)
# هنحسب متوسط كل السكورات لكل قسم
score_cols = [c for c in df.columns if "Score" in c]
avg_by_dept = (
    df.groupby("Department")[["Overall_Satisfaction_%"] + score_cols].mean().round(2)
)

# 3. الرسومات البيانية (Visualizations)

# أ- رسمة الرضا العام لكل قسم
plt.figure(figsize=(12, 6))
bar_plot = sns.barplot(
    data=df, x="Department", y="Overall_Satisfaction_%", palette="viridis"
)
plt.title("Overall Satisfaction % by Department", fontsize=15)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("overall_satisfaction.png")
print("✅ Saved: overall_satisfaction.png")

# ب- Heatmap لكل أنواع السكورات
plt.figure(figsize=(14, 8))
sns.heatmap(avg_by_dept[score_cols], annot=True, cmap="YlGnBu", fmt=".2f")
plt.title("Detailed Scores Heatmap by Department", fontsize=15)
plt.tight_layout()
plt.savefig("scores_heatmap.png")
print("✅ Saved: scores_heatmap.png")

# 4. حفظ الإحصائيات في ملف إكسيل جديد
with pd.ExcelWriter(output_excel) as writer:
    avg_by_dept.to_excel(writer, sheet_name="Avg Scores by Dept")
    df["Department"].value_counts().to_excel(writer, sheet_name="Employee Count")

print(f"✅ Final Summary Saved to: {output_excel}")
print("🚀 Done! All reports generated.")
