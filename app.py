import streamlit as st
import pandas as pd
from io import BytesIO

# 1. إعدادات الصفحة
st.set_page_config(page_title="نظام المطابقة الذكي", page_icon="💰")
st.title("💰 System vs Bank Reconciliation")
st.write("ارفع ملف السيستم وملف البنك، والبرنامج هيطلعلك الفروقات أوتوماتيك.")

# 2. منطقة رفع الملفات
col1, col2 = st.columns(2)
with col1:
    uploaded_sales = st.file_uploader("ارفع ملف المبيعات (System)", type=["xlsx"])
with col2:
    uploaded_bank = st.file_uploader("ارفع كشف حساب البنك (Bank)", type=["xlsx"])

# 3. الزرار السحري
if uploaded_sales and uploaded_bank:
    st.success("تم استلام الملفات! جاري المعالجة...")

    # قراءة الملفات
    df_sales = pd.read_excel(uploaded_sales)
    df_bank = pd.read_excel(uploaded_bank)

    # توحيد الأسماء (Mapping)
    sales_mapping = {
        "Ticket No.": "Ticket_ID", 
        "Total Price": "System_Amount",
        "Amount": "System_Amount"
    }
    
    bank_mapping = {
        "Ref Number": "Ref_ID", 
        "Ref_No": "Ref_ID",
        "Amount (EGP)": "Bank_Amount",
        "Bank_Amount": "Bank_Amount",
        "Amount": "Bank_Amount"
    }

    df_sales = df_sales.rename(columns=sales_mapping)
    df_bank = df_bank.rename(columns=bank_mapping)

    # تنظيف المسافات (Trim)
    if "Ticket_ID" in df_sales.columns:
        df_sales["Ticket_ID"] = df_sales["Ticket_ID"].astype(str).str.strip()
    if "Ref_ID" in df_bank.columns:
        df_bank["Ref_ID"] = df_bank["Ref_ID"].astype(str).str.strip()

    # --- المعالجة والدمج ---
    merged_df = pd.merge(
        df_sales, df_bank, left_on="Ticket_ID", right_on="Ref_ID", how="left"
    )

    # --- الكود الذكي (تصليح مشكلة KeyError) ---
    if "Bank_Amount" in merged_df.columns:
        bank_col = "Bank_Amount"
    elif "Bank_Amount_y" in merged_df.columns:
        bank_col = "Bank_Amount_y"
    else:
        st.error("🚨 مش لاقي عمود الفلوس! اتأكد من الأسماء.")
        st.stop()

    # الحساب
    merged_df["Difference"] = merged_df["System_Amount"] - merged_df[bank_col]

    # ==========================================
    # 🧹 تنظيف الأرقام (السطر الجديد اهو) 🧹
    # ==========================================
    # بنقوله: أي رقم في الجدول قربه لأقرب رقمين عشريين بس
    merged_df = merged_df.round(2)
    # ==========================================

    # تحديد الحالة Logic
    def get_status(row):
        if pd.isna(row[bank_col]):
            return "CRITICAL: Missing Payment"
        elif row["Difference"] != 0:
            return "WARNING: Mismatch"
        else:
            return "MATCHED"

    merged_df["Status"] = merged_df.apply(get_status, axis=1)

    # عرض النتيجة
    st.subheader("📊 نظرة سريعة على النتائج:")

    def color_status(val):
        color = (
            "green" if val == "MATCHED" else "red" if "CRITICAL" in val else "orange"
        )
        return f"color: {color}; font-weight: bold"

    try:
        # هنا كمان بنجبره يعرض رقمين بس في المتصفح
        st.dataframe(merged_df.style.applymap(color_status, subset=["Status"]).format(precision=2))
    except:
        st.dataframe(merged_df)

    # تحميل التقرير
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        merged_df.to_excel(writer, index=False, sheet_name="Report")

    st.download_button(
        label="📥 تحميل التقرير النهائي (Excel)",
        data=output.getvalue(),
        file_name="Final_Reconciliation_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

else:
    st.info("مستني الملفات يا هندسة... 📂")