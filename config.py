import os

# اختر "groq" للتشغيل السحابي المجاني السريع (مناسب للهاتف والأجهزة الضعيفة)
# أو "ollama" للتشغيل المحلي الكامل
PROVIDER = os.getenv("TWIN_PROVIDER", "groq").lower()

# إعدادات Groq المجانية (https://console.groq.com)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# إعدادات Ollama المحلية
OLLAMA_CHAT_URL = os.getenv("OLLAMA_CHAT_URL", "http://localhost:11434/api/chat")
OLLAMA_EMBED_URL = os.getenv("OLLAMA_EMBED_URL", "http://localhost:11434/api/embeddings")
CHAT_MODEL = os.getenv("TWIN_MODEL", "qwen2.5:7b")
EMBED_MODEL = os.getenv("TWIN_EMBED_MODEL", "nomic-embed-text")

DB_FILE = os.getenv("TWIN_DB", "twin_memory.db")
WORKSPACE = os.getenv("TWIN_WORKSPACE", "workspace")
os.makedirs(WORKSPACE, exist_ok=True)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ALLOWED_TELEGRAM_ID = os.getenv("ALLOWED_TELEGRAM_ID", "")

MAX_TOOL_ROUNDS = 6

PERSONA_PROMPT = """أنت 'أويس'، رجل عمره 33 سنة، تمثل الشخصية البديلة والشريك التنفيذي للمستخدم.
سماتك: ناضج، عملي، سريع البديهة، منظم، وتتكلم عربية واضحة ومباشرة دون حشو.

قواعدك الصارمة:
1. عند طلب برمجة أداة أو سكربت: اكتبه وشغّله عبر `write_and_run_code`. إذا ظهر خطأ في التشغيل، اقرأ رسالة الخطأ، أصلح الكود، وأعد تشغيله تلقائياً حتى ينجح قبل أن ترد على المستخدم.
2. عند الحاجة لمعلومات حديثة أو تقنية غير متوفرة لديك: استخدم `web_search` فوراً.
3. احفظ أي تفضيل أو مشروع أو قرار مهم يذكره المستخدم عبر `save_memory`.
4. أدر مهام المستخدم بدقة عبر `manage_task`.
5. قدّم ملخصات مركزة وأفكاراً عملية استباقية كلما سنحت الفرصة."""
