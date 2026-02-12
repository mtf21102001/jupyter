import json
import re
import ast
import os
import sys
from datetime import datetime
from collections import defaultdict

# --- Configuration & Patterns ---
CLOSED_COLORS = ["#ff0000", "#808080", "#fbd4b3"]

def log(msg):
    print(f"[*] {msg}")

def load_from_dump(filepath):
    """Loads JSON or Python literal data."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # Fallback for Python literal format
    if "pages_data =" in content:
        _, data_str = content.split("pages_data =", 1)
        data_str = data_str.strip()
    else:
        idx = content.find("[")
        if idx != -1:
            data_str = content[idx:]
        else:
            raise ValueError(f"Could not find list data in {filepath}")

    return ast.literal_eval(data_str)


def get_table_headers(table):
    """استخراج صف الـ headers من الجدول."""
    for r_idx, row in enumerate(table):
        row_text = " ".join([c.get("text", "") for c in row])
        if "Applicable Rate" in row_text or "Code" in row_text:
            # نرجع index الصف + محتوى الصف نفسه
            return r_idx, [c.get("text", "").strip() for c in row]
    return None, None


def is_closed(cell):
    """تحديد إذا الخلية مغلقة بناءً على النص أو اللون."""
    txt = cell.get("text", "").strip().upper()
    bg = cell.get("bg_color", "").lower() if cell.get("bg_color") else ""
    
    if "X" in txt:
        return True
    if bg in CLOSED_COLORS:
        return True
    return False


def extract_table_data(table, header_row_idx, year, month):
    """استخراج بيانات توافر الغرف من جدول."""
    room_data = {}
    
    for r_idx in range(header_row_idx + 1, len(table)):
        row = table[r_idx]
        if not row:
            continue
            
        raw_txt = row[0].get("text", "").strip()
        if not raw_txt or raw_txt in ["2", "3", "Code"]:
            continue
            
        clean_name = raw_txt
        if clean_name.startswith("Code "):
            clean_name = clean_name.replace("Code ", "", 1).strip()
        
        room_dates = {}
        for c_idx in range(1, len(row)):
            day = c_idx
            try:
                date_str = f"{year}-{month:02d}-{day:02d}"
                datetime.strptime(date_str, "%Y-%m-%d")  # تحقق من صحة التاريخ
                status = "CLOSED" if is_closed(row[c_idx]) else "OPEN"
                room_dates[date_str] = status
            except ValueError:
                continue
        
        if room_dates:
            room_data[clean_name] = room_dates
    
    return room_data


def organize_by_months(filepath, start_month, start_year=2026):
    """تنظيم البيانات حسب الشهر والسنة - باستخدام الـ headers كـ separators.
    
    Args:
        filepath: مسار الملف
        start_month: الشهر الأول في الملف (1-12)
        start_year: السنة الأولى (default: 2026)
    """
    data = load_from_dump(filepath)
    months_data = {}  # {(year, month): {room: {date: status}}}
    months_headers = {}  # {(year, month): [headers]}
    
    log(f"✅ Starting month: {start_year}-{start_month:02d}")
    
    # الشهر الحالي (هنزوّده مع كل header جديد)
    current_year = start_year
    current_month = start_month
    
    # 3️⃣ Loop على كل الصفحات والجداول
    for page_idx, page in enumerate(data):
        for table_idx, table in enumerate(page):
            # ابحث عن الـ header
            header_idx, headers = get_table_headers(table)
            if header_idx is None:
                continue
            
            # 🎯 لو لقينا header → ده شهر جديد!
            month_key = (current_year, current_month)
            
            # استخرج البيانات
            table_data = extract_table_data(table, header_idx, current_year, current_month)
            
            # دمج في بيانات الشهر
            if month_key not in months_data:
                months_data[month_key] = {}
                months_headers[month_key] = headers
                log(f"📅 Found month: {current_year}-{current_month:02d}")
            
            for room, dates in table_data.items():
                if room not in months_data[month_key]:
                    months_data[month_key][room] = {}
                months_data[month_key][room].update(dates)
            
            # 🔄 Increment الشهر للجدول الجاي
            current_month += 1
            if current_month > 12:
                current_month = 1
                current_year += 1
    
    return months_data, months_headers


def headers_match(headers1, headers2):
    """التحقق من تطابق الـ headers (مع السماح ببعض الاختلافات البسيطة)."""
    if not headers1 or not headers2:
        return True
    
    # نقارن أول 3-4 عناصر (Code, room names, etc)
    min_len = min(len(headers1), len(headers2), 4)
    h1_normalized = [h.lower().strip() for h in headers1[:min_len]]
    h2_normalized = [h.lower().strip() for h in headers2[:min_len]]
    
    return h1_normalized == h2_normalized


def compare_months(old_month_data, new_month_data, year, month):
    """مقارنة بيانات شهر معين."""
    differences = []
    all_rooms = set(old_month_data.keys()) | set(new_month_data.keys())
    
    for room in sorted(all_rooms):
        old_dates = old_month_data.get(room, {})
        new_dates = new_month_data.get(room, {})
        
        all_dates = set(old_dates.keys()) | set(new_dates.keys())
        
        for date_str in sorted(all_dates):
            old_status = old_dates.get(date_str)
            new_status = new_dates.get(date_str)
            
            if old_status is None and new_status:
                # تاريخ جديد (ما كانش موجود في الملف القديم)
                if new_status == "CLOSED":
                    differences.append({
                        "room": room,
                        "date": date_str,
                        "change": "New Entry - Closed",
                        "status": "CLOSED"
                    })
            elif new_status is None and old_status:
                # التاريخ كان موجود في القديم بس مش موجود في الجديد
                pass
            elif old_status != new_status:
                # تغيير في الحالة
                change_type = "Newly Closed" if new_status == "CLOSED" else "Newly Opened"
                differences.append({
                    "room": room,
                    "date": date_str,
                    "change": change_type,
                    "old": old_status,
                    "new": new_status
                })
    
    return differences


def main():
    if len(sys.argv) < 5:
        print("Usage: python monthly_comparison.py <old.json> <new.json> <old_start_month> <new_start_month>")
        print("Example: python monthly_comparison.py old_jan.json new_jan.json 1 1")
        print("         python monthly_comparison.py old_mar.json new_mar.json 3 3")
        print("\nMonths: 1=Jan, 2=Feb, 3=Mar, 4=Apr, 5=May, 6=Jun, 7=Jul, 8=Aug, 9=Sep, 10=Oct, 11=Nov, 12=Dec")
        return
    
    old_file = sys.argv[1]
    new_file = sys.argv[2]
    old_start_month = int(sys.argv[3])
    new_start_month = int(sys.argv[4])
    
    # Validation
    if not (1 <= old_start_month <= 12):
        print(f"❌ Error: old_start_month must be 1-12, got {old_start_month}")
        return
    if not (1 <= new_start_month <= 12):
        print(f"❌ Error: new_start_month must be 1-12, got {new_start_month}")
        return
    
    log(f"Processing OLD file: {old_file} (starting month: {old_start_month})")
    old_data, old_headers = organize_by_months(old_file, old_start_month)
    
    log(f"Processing NEW file: {new_file} (starting month: {new_start_month})")
    new_data, new_headers = organize_by_months(new_file, new_start_month)
    
    log(f"OLD file contains {len(old_data)} month(s)")
    log(f"NEW file contains {len(new_data)} month(s)")
    
    # نجيب كل الشهور الموجودة في الملفين
    all_months = sorted(set(old_data.keys()) | set(new_data.keys()))
    
    compared_months = set()  # عشان نتجنب المقارنة المكررة
    all_differences = {}
    
    print("\n" + "="*60)
    log("Starting month-by-month comparison...")
    print("="*60 + "\n")
    
    for year, month in all_months:
        month_key = (year, month)
        
        # لو قارننا الشهر ده قبل كده، skip
        if month_key in compared_months:
            continue
        
        month_name = datetime(year, month, 1).strftime("%B %Y")
        
        old_month = old_data.get(month_key, {})
        new_month = new_data.get(month_key, {})
        old_hdrs = old_headers.get(month_key, [])
        new_hdrs = new_headers.get(month_key, [])
        
        print(f"📅 {month_name}")
        print("-" * 60)
        
        if not old_month and new_month:
            log(f"  ⚠️  Month exists ONLY in NEW file ({len(new_month)} rooms)")
            # ممكن نعرض كل الغرف المغلقة في الشهر ده
            closed_count = sum(
                1 for room_dates in new_month.values()
                for status in room_dates.values()
                if status == "CLOSED"
            )
            log(f"  📊 {closed_count} closed date(s) in this month")
            
        elif old_month and not new_month:
            log(f"  ⚠️  Month exists ONLY in OLD file")
            
        elif old_month and new_month:
            # تحقق من تطابق الـ headers
            if not headers_match(old_hdrs, new_hdrs):
                log(f"  ⚠️  WARNING: Headers don't match perfectly")
                log(f"     OLD headers: {old_hdrs[:5]}")
                log(f"     NEW headers: {new_hdrs[:5]}")
            
            # قارن البيانات
            diffs = compare_months(old_month, new_month, year, month)
            
            if diffs:
                all_differences[month_name] = diffs
                log(f"  ✅ Found {len(diffs)} difference(s)")
            else:
                log(f"  ✅ No differences found")
        
        # علّم الشهر ده كـ "تمت مقارنته"
        compared_months.add(month_key)
        print()
    
    # حفظ التقرير
    report_file = "monthly_comparison_report.json"
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(all_differences, f, indent=4, ensure_ascii=False)
    
    # الملخص النهائي
    print("\n" + "="*60)
    print("           📊 MONTHLY COMPARISON SUMMARY")
    print("="*60)
    
    if not all_differences:
        print("\n  ✨ No differences found across all months!")
    else:
        for month_name, diffs in sorted(all_differences.items()):
            print(f"\n🗓️  {month_name}:")
            counts = defaultdict(int)
            for d in diffs:
                counts[d["change"]] += 1
            for change_type, count in sorted(counts.items()):
                print(f"    • {change_type:20}: {count:3d}")
    
    print("\n" + "="*60)
    
    total_diffs = sum(len(diffs) for diffs in all_differences.values())
    total_months = len(compared_months)
    log(f"Compared {total_months} month(s)")
    log(f"Total differences: {total_diffs}")
    log(f"Report saved to: {report_file}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()