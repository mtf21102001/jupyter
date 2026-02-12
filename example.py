# تخيل إن ده شيت الإكسيل بتاعك
excel_sheet = {
    "Client_Name": ["Mohamed", "Ahmed", "Sarah"],
    "City":        ["Cairo", "Alex", "Giza"],
    "Debt":        [500, 0, 1200]
}

# مطلوب 1: اطبع اسم مدينة "Ahmed" (تلميح: هو تاني واحد)
# الكود: 
print(excel_sheet.get("City")[1])
# مطلوب 2: اطبع مديونية "Sarah" (تلميح: هي تالت واحدة)
# الكود: 
print(excel_sheet.get('Debt')[2])

# مطلوب 3: غير مديونية "Mohamed" خليها 0 (تلميح: هات مكانه وساويه بـ 0)
# الكود:
excel_sheet.get('Debt')[0]=0
print(excel_sheet.get('Debt')[0])