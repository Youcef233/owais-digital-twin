import os
import sys
import subprocess
from typing import Dict, Any
from config import WORKSPACE
from memory import save_memory, search_memory, manage_task

try:
    from duckduckgo_search import DDGS
except ImportError:
    DDGS = None


def write_and_run_code(filename: str, code: str) -> str:
    safe_name = os.path.basename(filename)
    if not safe_name.endswith(".py"):
        safe_name += ".py"
    path = os.path.join(WORKSPACE, safe_name)

    with open(path, "w", encoding="utf-8") as f:
        f.write(code)

    try:
        res = subprocess.run(
            [sys.executable, path],
            capture_output=True,
            text=True,
            timeout=20,
        )
        status = "نجح التشغيل (Exit Code 0)" if res.returncode == 0 else f"فشل التشغيل (Exit Code {res.returncode})"
        return (
            f"الملف: {safe_name}\n"
            f"الحالة: {status}\n"
            f"المخرجات (stdout):\n{res.stdout.strip()}\n"
            f"الأخطاء (stderr):\n{res.stderr.strip()}"
        )
    except subprocess.TimeoutExpired:
        return f"خطأ: انتهى وقت التشغيل (20 ثانية) للملف {safe_name}."
    except Exception as e:
        return f"خطأ غير متوقع أثناء التشغيل: {e}"


def read_workspace_file(filename: str) -> str:
    safe_name = os.path.basename(filename)
    path = os.path.join(WORKSPACE, safe_name)
    if not os.path.exists(path):
        return f"الملف {safe_name} غير موجود في {WORKSPACE}."
    with open(path, "r", encoding="utf-8") as f:
        return f.read()[:4000]


def web_search(query: str, max_results: int = 5) -> str:
    if DDGS is None:
        return "مكتبة duckduckgo-search غير مثبتة. ثبّتها عبر: pip install duckduckgo-search"
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        if not results:
            return "لم يتم العثور على نتائج."
        formatted = []
        for i, r in enumerate(results, 1):
            formatted.append(f"{i}. {r.get('title', '')}\n   {r.get('body', '')}\n   الرابط: {r.get('href', '')}")
        return "\n".join(formatted)
    except Exception as e:
        return f"تعذر البحث في الإنترنت: {e}"


TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "save_memory",
            "description": "احفظ أي تفضيل أو مشروع أو معلومة مهمة عن المستخدم في الذاكرة الدلالية الدائمة.",
            "parameters": {
                "type": "object",
                "properties": {"fact": {"type": "string"}},
                "required": ["fact"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_memory",
            "description": "ابحث دلالياً في ذاكرة المستخدم عن أفكار أو مشاريع أو تفضيلات سابقة.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "manage_task",
            "description": "إدارة مهام المستخدم: add لإضافة مهمة، done لإكمال مهمة برقمها، list لعرض المهام.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["add", "done", "list"]},
                    "title": {"type": "string"},
                    "task_id": {"type": "integer"},
                },
                "required": ["action"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_and_run_code",
            "description": "اكتب برنامج بايثون في ملف وشغّله. إذا عاد بخطأ، أصلح الكود وأعد استدعاء الأداة.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string"},
                    "code": {"type": "string"},
                },
                "required": ["filename", "code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_workspace_file",
            "description": "اقرأ محتوى ملف موجود في مجلد العمل workspace.",
            "parameters": {
                "type": "object",
                "properties": {"filename": {"type": "string"}},
                "required": ["filename"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "ابحث مجاناً في الإنترنت عن أحدث المعلومات أو الحلول البرمجية.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
]


def execute_tool(name: str, args: Dict[str, Any]) -> str:
    if name == "save_memory":
        return save_memory(**args)
    if name == "search_memory":
        return search_memory(**args)
    if name == "manage_task":
        return manage_task(**args)
    if name == "write_and_run_code":
        return write_and_run_code(**args)
    if name == "read_workspace_file":
        return read_workspace_file(**args)
    if name == "web_search":
        return web_search(**args)
    return f"أداة غير معروفة: {name}"
