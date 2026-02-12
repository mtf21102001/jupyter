# نظام الرد التلقائي على رسائل WhatsApp باستخدام n8n و Gemini

هذا المشروع يحتوي على workflow لـ n8n للرد التلقائي على رسائل WhatsApp الواردة باستخدام UltraMsg API و Google Gemini.

## المتطلبات

1. **حساب UltraMsg**: 
   - سجل في [UltraMsg](https://docs.ultramsg.com/)
   - أنشئ Instance جديد
   - امسح QR Code لربط حساب WhatsApp
   - احصل على `Instance ID` و `Token`

2. **مفتاح Google Gemini API**:
   - اذهب إلى [Google AI Studio](https://makersuite.google.com/app/apikey)
   - أنشئ مفتاح API جديد

3. **n8n**:
   - يمكنك استخدام n8n Cloud أو تثبيته محليًا
   - تأكد من أن n8n يمكن الوصول إليه من الإنترنت (للاستقبال webhooks)

## الإعداد

### 1. إعداد متغيرات البيئة في n8n

في n8n، اذهب إلى **Settings > Environment Variables** وأضف:

```
GEMINI_API_KEY=your_gemini_api_key_here
ULTRAMSG_INSTANCE=your_instance_id_here
ULTRAMSG_TOKEN=your_ultramsg_token_here
```

### 2. استيراد Workflow

1. افتح n8n
2. اذهب إلى **Workflows**
3. انقر على **Import from File**
4. اختر ملف `whatsapp-gemini-autoreply.json`

### 3. تكوين Webhook URL في UltraMsg

1. بعد تفعيل workflow في n8n، ستحصل على Webhook URL مثل:
   ```
   https://your-n8n-instance.com/webhook/whatsapp-webhook
   ```

2. في لوحة تحكم UltraMsg:
   - اذهب إلى إعدادات Instance الخاص بك
   - أضف Webhook URL في قسم Webhooks
   - تأكد من تفعيل webhook لاستقبال الرسائل الواردة

### 4. تفعيل Workflow

1. في n8n، انقر على **Active** لتفعيل workflow
2. تأكد من أن Webhook node نشط (يظهر علامة ✓ خضراء)

## كيفية العمل

1. **استقبال الرسالة**: Webhook node يستقبل الرسائل من UltraMsg
2. **التصفية**: يتم تصفية الرسائل النصية فقط (تجاهل الصور والملفات)
3. **معالجة بـ Gemini**: يتم إرسال نص الرسالة إلى Gemini API للحصول على رد ذكي
4. **إرسال الرد**: يتم إرسال الرد تلقائيًا عبر UltraMsg API إلى المرسل الأصلي

## هيكل Workflow

```
Webhook (استقبال) 
  ↓
IF (تصفية نصية)
  ↓
Gemini API (توليد رد)
  ↓
Code (معالجة)
  ↓
HTTP Request (إرسال عبر UltraMsg)
  ↓
Respond to Webhook
```

## تخصيص الردود

يمكنك تخصيص سلوك Gemini من خلال تعديل الـ prompt في node "Gemini API". على سبيل المثال:

```javascript
{
  "contents": [{
    "parts": [{
      "text": "أنت مساعد ذكي. رد على الرسالة التالية بطريقة مهذبة ومفيدة:\n\n{{ $json.body }}"
    }]
  }]
}
```

## استكشاف الأخطاء

### المشكلة: لا يتم استقبال الرسائل
- تأكد من تفعيل workflow في n8n
- تحقق من أن Webhook URL صحيح في UltraMsg
- تأكد من أن n8n يمكن الوصول إليه من الإنترنت

### المشكلة: لا يتم إرسال الردود
- تحقق من صحة `ULTRAMSG_INSTANCE` و `ULTRAMSG_TOKEN`
- تأكد من أن Instance في UltraMsg في حالة "authenticated"
- راجع Execution logs في n8n للتحقق من الأخطاء

### المشكلة: Gemini لا يرد
- تحقق من صحة `GEMINI_API_KEY`
- تأكد من أن لديك رصيد كافي في Google Cloud
- راجع logs في n8n لمعرفة رسالة الخطأ

## المراجع

- [وثائق UltraMsg API](https://docs.ultramsg.com/)
- [وثائق Google Gemini API](https://ai.google.dev/docs)
- [وثائق n8n](https://docs.n8n.io/)

## الترخيص

هذا المشروع مفتوح المصدر ويمكن استخدامه بحرية.


