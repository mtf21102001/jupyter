import pandas as pd
import sys
import os


def main():
    print("--- Start: Python Script is Running ---")

    # 1. تحديد مكان الملفات (عشان نضمن إنه يقرأ صح)
    # بيفترض إن ملفات الإكسيل جنبه في نفس الفولدر
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sales_file = os.path.join(current_dir, "messy_sales.xlsx")
    bank_file = os.path.join(current_dir, "messy_bank.xlsx")
    output_file = os.path.join(current_dir, "Final_Report_From_Script.xlsx")
    # 2. القراءة
    try:
        print("1. Loading Excel files...")
        df_sales = pd.read_excel(sales_file)
        df_bank = pd.read_excel(bank_file)
    except FileNotFoundError:
        print("Error: Files not found! Make sure excel files are in the same folder.")
        return
    # ==========================================
    # مرحلة 1: توحيد الأسماء (Standardization)
    # ==========================================
    # القاموس السحري: بنقوله "لو لقيت الاسم ده، خليه كذا"
    sales_mapping = {
        'Ticket No.': 'Ticket_ID',    # بنوحد الاسم لـ Ticket_ID
        'Total Price': 'System_Amount'
    }
    
    bank_mapping = {
        'Ref Number': 'Ref_ID',       # بنوحد الاسم لـ Ref_ID
        'Amount (EGP)': 'Bank_Amount'
    }
    # التنفيذ: إعادة التسمية
    df_sales = df_sales.rename(columns=sales_mapping)
    df_bank = df_bank.rename(columns=bank_mapping)
    
    print("✅ تم توحيد أسماء الأعمدة بنجاح.")
    # ==========================================
    # مرحلة 2: تنظيف النصوص (مهمة جداً!)
    # ==========================================
    # عشان لو فيه مسافات مخفية يمين أو شمال تشيلها
    # لازم نحول العمود لنص الأول (.astype(str)) عشان نضمن الأمان
    
    if 'Ticket_ID' in df_sales.columns:
        df_sales['Ticket_ID'] = df_sales['Ticket_ID'].astype(str).str.strip()
        
    if 'Ref_ID' in df_bank.columns:
        df_bank['Ref_ID'] = df_bank['Ref_ID'].astype(str).str.strip()
        
    print("✅ تم تنظيف المسافات الزيادة.")
    # ==========================================
    # مرحلة 3: المعالجة (The Logic)
    # ==========================================
    print("2. Processing Data...")
    merged_df = pd.merge(
        df_sales, df_bank, left_on="Ticket_ID", right_on="Ref_ID", how="left"
    )

    merged_df["Difference"] = merged_df["System_Amount"] - merged_df["Bank_Amount"]

    def get_status(row):
        if pd.isna(row["Bank_Amount"]):
            return "CRITICAL: Missing Payment ❌"
        elif row["Difference"] != 0:
            return "WARNING: Mismatch ⚠️"
        else:
            return "MATCHED ✅"

    merged_df["Status"] = merged_df.apply(get_status, axis=1)

    # 4. التصدير
    # (مهم: لازم نقفل ملف الإكسيل لو مفتوح عشان ميديناش Error)
    try:
        merged_df.to_excel(output_file, index=False)
        print(f"3. Success! Report saved to: {output_file}")
    except PermissionError:
        print("ERROR: Please close the Excel file and try again!")


if __name__ == "__main__":
    main()
