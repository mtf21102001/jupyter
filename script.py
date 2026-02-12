import pandas as pd
import os


def run_reconciliation():
    print("--- 1. بدء عملية المطابقة (Starting Reconciliation) ---")

    # ==========================================
    # 1. الداتا (في الحقيقة هنقرأ من ملفات Excel هنا)
    # ==========================================
    # ملحوظة: في الشغل الحقيقي هنبدل السطور دي بـ:
    # df_sales = pd.read_excel('sales_system.xlsx')

    sales_data = {
        "Ticket_ID": ["T101", "T102", "T103", "T104", "T105"],
        "System_Amount": [1000, 1500, 2000, 1000, 3000],
    }
    df_sales = pd.DataFrame(sales_data)

    bank_data = {
        "Ref_ID": ["T101", "T102", "T104", "T105"],
        "Bank_Amount": [1000, 1450, 1000, 3000],
    }
    df_bank = pd.DataFrame(bank_data)

    # ==========================================
    # 2. المعالجة (The Logic)
    # ==========================================
    print("... جاري مطابقة البيانات ...")

    # دمج الجدولين
    merged_df = pd.merge(
        df_sales, df_bank, left_on="Ticket_ID", right_on="Ref_ID", how="left"
    )

    # حساب الفرق وتحديد الحالة
    merged_df["Difference"] = merged_df["System_Amount"] - merged_df["Bank_Amount"]

    def get_status(row):
        if pd.isna(row["Bank_Amount"]):
            return "CRITICAL: Missing Payment"
        elif row["Difference"] != 0:
            return "WARNING: Mismatch"
        else:
            return "MATCHED"

    merged_df["Status"] = merged_df.apply(get_status, axis=1)

    # ==========================================
    # 3. التصدير (Export)
    # ==========================================
    output_file = "Reconciliation_Result.xlsx"
    merged_df.to_excel(output_file, index=False)

    print(f"--- 2. تم الحفظ بنجاح في ملف: {output_file} ✅ ---")


# تشغيل الدالة
if __name__ == "__main__":
    run_reconciliation()
