# أويس v2 — التوأم الرقمي التنفيذي (Digital Twin 33)

النسخة الثانية الاحترافية والمجانية 100% من الشخصية الرقمية البديلة (رجل بعمر 33 سنة) بمعمارية معيارية:

## المزايا الجديدة في v2
- **ذاكرة دلالية (Local Vector RAG):** حفظ واسترجاع الأفكار والتفضيلات بالمعنى عبر `nomic-embed-text` و SQLite.
- **برمجة ذاتية التصحيح (Self-Healing):** يكتب الأكواد ويشغّلها، وإذا ظهر خطأ يقرأه ويصلحه تلقائياً حتى ينجح.
- **بحث مجاني في الإنترنت:** عبر `duckduckgo-search` دون الحاجة لأي مفتاح API.
- **تشغيل مزدوج (CLI + Telegram):** تواصل معه من الطرفية أو من هاتفك عبر بوت تيليغرام خاص محمي بـ User ID.

## التثبيت والتشغيل
1. حمّل النماذج المحلية عبر [Ollama](https://ollama.com):
```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```
2. ثبّت المتطلبات:
```bash
pip install -r requirements.txt
```
3. للتشغيل في الطرفية:
```bash
python main.py
```
4. للتشغيل كبوت تيليغرام (اضبط `TELEGRAM_BOT_TOKEN` و `ALLOWED_TELEGRAM_ID` أولاً):
```bash
python main.py --telegram
```
