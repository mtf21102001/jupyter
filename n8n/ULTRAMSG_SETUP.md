# دليل إعداد UltraMsg Webhook

## الخطوات التفصيلية لإعداد UltraMsg

### 1. إنشاء حساب UltraMsg

1. اذهب إلى [UltraMsg](https://ultramsg.com/)
2. سجل حساب جديد
3. بعد تسجيل الدخول، اذهب إلى Dashboard

### 2. إنشاء Instance جديد

1. في Dashboard، انقر على **"Create Instance"** أو **"إنشاء Instance"**
2. اختر اسمًا للـ Instance (مثل: "My WhatsApp Bot")
3. بعد الإنشاء، ستحصل على:
   - **Instance ID**: مثل `instance12345`
   - **Token**: مثل `abc123def456...`

### 3. ربط WhatsApp

1. في صفحة Instance، انقر على **"Get QR Code"** أو **"احصل على QR Code"**
2. افتح WhatsApp على هاتفك
3. اذهب إلى **Settings > Linked Devices > Link a Device**
4. امسح QR Code
5. انتظر حتى يظهر **"Auth Status: authenticated"**

### 4. إعداد Webhook في UltraMsg

بعد تفعيل workflow في n8n، ستحصل على Webhook URL مثل:
```
https://your-n8n-instance.com/webhook/whatsapp-webhook
```

#### في لوحة تحكم UltraMsg:

1. اذهب إلى إعدادات Instance الخاص بك
2. ابحث عن قسم **"Webhooks"** أو **"Callbacks"**
3. أضف Webhook URL في الحقل المخصص
4. تأكد من تفعيل:
   - ✅ **Incoming Messages** (الرسائل الواردة)
   - ✅ **Message Status** (حالة الرسائل - اختياري)

### 5. هيكل البيانات المتوقع من UltraMsg

عند استقبال رسالة، UltraMsg سيرسل بيانات بهذا الشكل:

```json
{
  "type": "text",
  "from": "201234567890",
  "to": "your_instance_id",
  "body": "مرحباً، كيف حالك؟",
  "instance": "instance12345",
  "messageId": "msg_123456",
  "timestamp": 1234567890
}
```

#### أنواع الرسائل المدعومة:

- **text**: رسائل نصية
- **image**: صور
- **video**: فيديو
- **audio**: صوت
- **document**: مستندات

**ملاحظة**: Workflow الحالي يعالج الرسائل النصية فقط. يمكنك توسيعه لمعالجة أنواع أخرى.

### 6. اختبار Webhook

#### اختبار يدوي باستخدام cURL:

```bash
curl -X POST https://your-n8n-instance.com/webhook/whatsapp-webhook \
  -H "Content-Type: application/json" \
  -d '{
    "type": "text",
    "from": "201234567890",
    "body": "اختبار",
    "instance": "your_instance_id"
  }'
```

#### اختبار من WhatsApp:

1. أرسل رسالة نصية إلى رقم WhatsApp المرتبط بـ Instance
2. تحقق من Execution logs في n8n
3. يجب أن تستقبل ردًا تلقائيًا

### 7. استكشاف الأخطاء الشائعة

#### المشكلة: لا يتم استقبال الرسائل

**الحلول:**
- تأكد من تفعيل workflow في n8n
- تحقق من أن Webhook URL صحيح في UltraMsg
- تأكد من أن n8n يمكن الوصول إليه من الإنترنت
- تحقق من أن Instance في حالة "authenticated"

#### المشكلة: رسالة خطأ "Invalid token"

**الحلول:**
- تحقق من صحة `ULTRAMSG_TOKEN` في Environment Variables
- تأكد من نسخ Token بالكامل بدون مسافات إضافية

#### المشكلة: رسالة خطأ "Instance not found"

**الحلول:**
- تحقق من صحة `ULTRAMSG_INSTANCE` في Environment Variables
- تأكد من أن Instance ID صحيح من Dashboard

### 8. مراقبة الرسائل

يمكنك مراقبة الرسائل الواردة والصادرة من:

1. **UltraMsg Dashboard**: 
   - اذهب إلى Instance > Messages
   - ستجد سجل جميع الرسائل

2. **n8n Executions**:
   - اذهب إلى Executions في n8n
   - ستجد سجل تنفيذ كل workflow مع البيانات الكاملة

### 9. تحسينات إضافية

#### إضافة معالجة للصور:

يمكنك إضافة node جديد لمعالجة الصور باستخدام Gemini Vision API:

```javascript
// في Code node
const imageUrl = $json.image || $json.mediaUrl;
// إرسال الصورة إلى Gemini Vision API
```

#### إضافة قاعدة بيانات:

يمكنك حفظ المحادثات في قاعدة بيانات:
- إضافة node MySQL/PostgreSQL
- حفظ الرسائل الواردة والصادرة
- إضافة سياق للمحادثات السابقة

#### إضافة معالجة للأخطاء:

- إضافة Error Trigger node
- إرسال إشعارات عند فشل الإرسال
- حفظ الأخطاء في سجل

## المراجع

- [وثائق UltraMsg API](https://docs.ultramsg.com/)
- [UltraMsg Dashboard](https://ultramsg.com/dashboard)


