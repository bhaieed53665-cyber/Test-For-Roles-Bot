"""
كل إعدادات البوت تُقرأ من متغيرات البيئة هون بمكان واحد.
لا يوجد أي معرف (ID) مكتوب مباشرة داخل باقي ملفات الكود.
"""

import os

from dotenv import load_dotenv

load_dotenv()


def _get_int_env(name: str, default: int = 0) -> int:
    value = os.getenv(name, str(default))
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _get_id_list_env(name: str) -> list[int]:
    raw = os.getenv(name, "")
    return [int(cid.strip()) for cid in raw.split(",") if cid.strip()]


TOKEN = os.getenv("DISCORD_TOKEN")

# قنوات ومعرفات أساسية (كانت هاردكود بالكود القديم، الآن كلها من الـ env)
TICKET_CHANNEL_ID = _get_int_env("TICKET_CHANNEL_ID")
ADMIN_USER_ID = _get_int_env("ADMIN_USER_ID")
LOG_CHANNEL_ID = _get_int_env("LOG_CHANNEL_ID")
VIP_CHANNEL_ID = _get_int_env("VIP_CHANNEL_ID")

# قناة سجل التدقيق (اختيارية) - لو تُركت فارغة، سجل التدقيق بيتخزن بقاعدة البيانات فقط
# بدون إرسال Embed مباشر لأي قناة
AUDIT_CHANNEL_ID = _get_int_env("AUDIT_CHANNEL_ID")

AUTO_REACT_CHANNEL_IDS = _get_id_list_env("AUTO_REACT_CHANNEL_IDS")
AUTO_REACT_EMOJI = os.getenv("AUTO_REACT_EMOJI", "📷")

# قنوات "صور فقط": أي رسالة بهاي القنوات ما فيها صورة مرفقة بينحذف تلقائياً
IMAGE_ONLY_CHANNEL_IDS = _get_id_list_env("IMAGE_ONLY_CHANNEL_IDS")

# مدة بقاء رسالة التنبيه (بالثواني) قبل ما تنحذف هي كمان، حتى ما تبقى القناة فوضى
IMAGE_ONLY_WARNING_DELETE_AFTER = _get_int_env("IMAGE_ONLY_WARNING_DELETE_AFTER", 6)

MAX_SHARED_MEMBERS = _get_int_env("MAX_SHARED_MEMBERS", 2)

# معرّف الكاتقوري (Category) اللي بينعمل جواته الرومات الصوتية الخاصة بالمشتركين.
# بتحدده من Variables بـ Railway باسم VOICE_CATEGORY_ID
VOICE_CATEGORY_ID = _get_int_env("VOICE_CATEGORY_ID")

# مسار ملف SQLite القديم - بيُستخدم فقط بسكربت الهجرة migrate_sqlite_to_postgres.py
DB_PATH = os.getenv("SQLITE_DB_PATH", "subscriptions.db")

# رابط الاتصال بقاعدة بيانات PostgreSQL
# مثال: postgresql://user:password@host:5432/dbname
DATABASE_URL = os.getenv("DATABASE_URL")

# فحص الصور غير اللائقة (Sightengine) - سجل حساب مجاني من sightengine.com
SIGHTENGINE_API_USER = os.getenv("SIGHTENGINE_API_USER", "")
SIGHTENGINE_API_SECRET = os.getenv("SIGHTENGINE_API_SECRET", "")

# عتبة الحساسية (0 إلى 1) - كل ما قلّت كل ما صار الفحص أشد صرامة
NSFW_THRESHOLD = float(os.getenv("NSFW_THRESHOLD", "0.55"))
