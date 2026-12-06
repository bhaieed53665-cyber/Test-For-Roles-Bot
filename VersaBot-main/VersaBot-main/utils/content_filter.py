"""
فحص النصوص (متل اسم الرتبة) والتأكد من عدم احتوائها على ألفاظ بذيئة
بالعربي أو الإنجليزي، مع دعم لكشف محاولات التحايل (تكرار حروف، رموز بدل حروف).

الاستخدام:
    from utils.content_filter import contains_profanity
    ok, matched = contains_profanity("اسم الرتبة")
    if not ok:
        # ارفض العملية
"""

import re
import unicodedata

try:
    from better_profanity import profanity as _en_profanity
    _en_profanity.load_censor_words()
    _HAS_BETTER_PROFANITY = True
except ImportError:
    _HAS_BETTER_PROFANITY = False

# قائمة جذور عربية بذيئة/مسيئة شائعة. وسّعها حسب الحاجة (بدون تشكيل).
ARABIC_BAD_ROOTS = {
    # ألفاظ جنسية/بذيئة
    "كس", "طيز", "زب", "شرموط", "شرموطة", "قحبة", "عاهرة",
    "منيك", "منيوك", "خرا", "خره", "كسمك", "كسختك",
    "زانية", "لوطي", "خول", "متناك",
    "نيك", "نياك", "ينيك", "ينيكك", "معرص", "قواد", "قحبه",
    "شرموطه", "منيوكه", "واطي", "وسخ", "زبي",

    # شتائم عائلية/شخصية
    "ابن كلب", "ابن الكلب", "بنت كلب", "كلب", "حمار", "حيوان",
    "ابن حرام", "بنت حرام", "حقير", "نذل", "وقح", "زفت", "غبي",
    "احا", "تفو", "يلعن", "لعنة عليك",

    # سب الدين والإلحاد كشتيمة
    "كافر", "كفر", "ملحد", "الحاد", "لعنة الله", "الله يلعنك",
    "يلعن دينك", "دين امك", "سب الدين", "شتم الدين", "يخرب دينك",
    "لعنة على دينك", "دين ابوك",
}

_LEET_MAP = str.maketrans({
    "0": "و", "1": "ا", "3": "ع", "4": "ا", "@": "ا",
    "$": "س", "*": "", "-": "", "_": "", ".": "", " ": "",
})

# \u0627\u0644\u062A\u0634\u0643\u064A\u0644 + \u0627\u0644\u062A\u0637\u0648\u064A\u0644 (\u0640) \u0639\u0634\u0627\u0646 \u0645\u0627 \u064A\u064F\u0633\u062A\u062E\u062F\u0645\u0648\u0627 \u0644\u0644\u062A\u062D\u0627\u064A\u0644 \u0639\u0644\u0649 \u0627\u0644\u0641\u0644\u062A\u0631
_ARABIC_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_ZERO_WIDTH = re.compile(r"[\u200B-\u200F\uFEFF]")

# \u0641\u0627\u0635\u0644 \u0627\u0644\u0643\u0644\u0645\u0627\u062A: \u0623\u064A \u0634\u064A \u0645\u0634 \u062D\u0631\u0641/\u0631\u0642\u0645
_WORD_SPLIT = re.compile(r"[\W_]+", re.UNICODE)

# \u0627\u0644\u062C\u0630\u0648\u0631 \u0628\u0637\u0648\u0644 4 \u062D\u0631\u0648\u0641 \u0623\u0648 \u0623\u0643\u062A\u0631 \u0628\u062A\u0646\u0637\u0627\u0628\u0642 \u0643\u062C\u0632\u0621 \u0645\u0646 \u0627\u0644\u0643\u0644\u0645\u0629 (\u0645\u062A\u0644: \u0634\u0631\u0645\u0648\u0637\u0629\u060C \u0645\u0646\u064A\u0648\u0643\u0647)\u060C
# \u0623\u0645\u0627 \u0627\u0644\u062C\u0630\u0648\u0631 \u0627\u0644\u0642\u0635\u064A\u0631\u0629 (\u0643\u0633\u060C \u0632\u0628\u060C \u0646\u064A\u0643...) \u0641\u0628\u062A\u0646\u0637\u0627\u0628\u0642 \u0641\u0642\u0637 \u0643\u0640 \u0643\u0644\u0645\u0629 \u0643\u0627\u0645\u0644\u0629 \u0623\u0648 \u0643\u0644\u0645\u0629 + \u0636\u0645\u064A\u0631
# (\u0643\u060C \u0643\u0645\u060C \u0647\u060C \u0647\u0627\u060C \u0647\u0645\u060C \u064A\u060C \u0646\u0627) \u062D\u062A\u0649 \u0645\u0627 \u062A\u0646\u0631\u0641\u0636 \u0623\u0633\u0645\u0627\u0621 \u0639\u0627\u062F\u064A\u0629 \u0628\u0633 \u0644\u0623\u0646\u0647\u0627 \u0628\u062A\u062D\u062A\u0648\u064A \u0646\u0641\u0633 \u0627\u0644\u062D\u0631\u0648\u0641.
_MIN_SUBSTRING_ROOT_LEN = 4
_SHORT_ROOT_SUFFIXES = {"\u0643", "\u0643\u0645", "\u0647", "\u0647\u0627", "\u0647\u0645", "\u064A", "\u0646\u0627"}


def _normalize_arabic(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = _ZERO_WIDTH.sub("", text)
    text = _ARABIC_DIACRITICS.sub("", text)
    text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    text = text.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    text = re.sub(r"(.)\1{1,}", r"\1", text)
    return text


def _arabic_tokens(text: str) -> list[str]:
    """يقسّم النص (بعد التطبيع) لكلمات، وبيضيف كلمات إضافية ناتجة عن دمج الحروف المفردة
    المتتالية، عشان نمسك محاولات التحايل متل: 'ك س م ك' أو 'ك.س.م.ك' أو 'ك-س-م-ك'."""
    tokens = [t for t in _WORD_SPLIT.split(_normalize_arabic(text)) if t]

    merged_runs = []
    current_run = []
    for token in tokens:
        if len(token) == 1:
            current_run.append(token)
        else:
            if len(current_run) >= 2:
                merged_runs.append("".join(current_run))
            current_run = []
    if len(current_run) >= 2:
        merged_runs.append("".join(current_run))

    return tokens + merged_runs


def _matches_root(tokens: list[str], padded_text: str, root_norm: str) -> bool:
    if " " in root_norm:
        # جذر من أكتر من كلمة (متل: ابن كلب): لازم يظهر ككلمات كاملة ورا بعض
        return f" {root_norm} " in padded_text
    if len(root_norm) >= _MIN_SUBSTRING_ROOT_LEN:
        return any(root_norm in token for token in tokens)
    for token in tokens:
        if token == root_norm:
            return True
        if token.startswith(root_norm) and token[len(root_norm):] in _SHORT_ROOT_SUFFIXES:
            return True
    return False


def _normalize_generic(text: str) -> str:
    text = text.lower().translate(_LEET_MAP)
    text = re.sub(r"(.)\1{1,}", r"\1", text)
    return text


def contains_profanity(text: str) -> tuple[bool, str | None]:
    """
    يرجع (is_clean, matched_word_or_None).
    is_clean=True يعني النص نظيف ومقبول.
    """
    if not text or not text.strip():
        return True, None

    tokens = _arabic_tokens(text)
    padded_text = " " + " ".join(tokens) + " "
    normalized_generic = _normalize_generic(text)

    for root in ARABIC_BAD_ROOTS:
        root_norm = _normalize_arabic(root)
        if _matches_root(tokens, padded_text, root_norm):
            return False, root

    if _HAS_BETTER_PROFANITY:
        if _en_profanity.contains_profanity(text) or _en_profanity.contains_profanity(normalized_generic):
            return False, "english-profanity"

    return True, None
