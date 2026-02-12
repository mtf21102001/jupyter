import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# تحميل الداتا الأصلية
file_path = "Employee Survey.xlsx"
df = pd.read_excel(file_path)

# تنظيف أسماء الأعمدة
df.columns = [c.strip().replace("\n", " ") for c in df.columns]

current_count = len(df)
target_count = 1000
needed_count = target_count - current_count

if needed_count <= 0:
    print(f"File already has {current_count} rows.")
    exit()

print(f"Current rows: {current_count}. Adding {needed_count} more...")

# استخراج القيم المتاحة عشان نولّد داتا شبهها
departments = df["Department"].unique().tolist()
positions = df["Position"].unique().tolist()
languages = df["Language"].unique().tolist()

# توليد داتا عشوائية
new_data = []
last_timestamp = pd.to_datetime(df["Timestamp"]).max()

for i in range(needed_count):
    # وقت عشوائي بعد آخر تسجيل
    last_timestamp += timedelta(minutes=random.randint(10, 60))

    row = {
        "Timestamp": last_timestamp,
        "Language": random.choice(languages),
        "Department": random.choice(departments),
        "Position": random.choice(positions),
        "Overall_Satisfaction_%": random.randint(40, 100),
    }

    # توليد سكورات عشوائية (من 1 لـ 5)
    for col in df.columns:
        if "Score" in col:
            row[col] = round(random.uniform(2.0, 5.0), 2)

    new_data.append(row)

# تحويل الداتا الجديدة لـ DataFrame ودمجها
new_df = pd.DataFrame(new_data)
final_df = pd.concat([df, new_df], ignore_index=True)

# حفظ الملف الأصلي (نسخة احتياطية الأول)
# os.rename(file_path, "Employee Survey_Backup.xlsx")
final_df.to_excel(file_path, index=False)

print(f"✅ Success! File now has {len(final_df)} rows.")
