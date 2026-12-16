import json
from typing import List, Dict
import requests
from config import (
    PROVIDER,
    GROQ_API_KEY,
    GROQ_CHAT_URL,
    GROQ_MODEL,
    OLLAMA_CHAT_URL,
    CHAT_MODEL,
    PERSONA_PROMPT,
    MAX_TOOL_ROUNDS,
)
from memory import get_context_snapshot
from tools import TOOLS_SCHEMA, execute_tool


class DigitalTwinAgent:
    def __init__(self):
        self.history: List[Dict] = []

    def _call_llm(self, messages: List[Dict]) -> Dict:
        if PROVIDER == "groq":
            if not GROQ_API_KEY:
                raise ValueError("يرجى ضبط مفتاح GROQ_API_KEY المجاني أولاً.")
            resp = requests.post(
                GROQ_CHAT_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": GROQ_MODEL,
                    "messages": messages,
                    "tools": TOOLS_SCHEMA,
                    "tool_choice": "auto",
                },
                timeout=60,
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]

        resp = requests.post(
            OLLAMA_CHAT_URL,
            json={
                "model": CHAT_MODEL,
                "messages": messages,
                "tools": TOOLS_SCHEMA,
                "stream": False,
            },
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json().get("message", {})

    def ask(self, user_input: str) -> str:
        context = get_context_snapshot(user_input)
        system_msg = {
            "role": "system",
            "content": f"{PERSONA_PROMPT}\n\n--- السياق المسترجع ---\n{context}",
        }
        self.history.append({"role": "user", "content": user_input})

        for _ in range(MAX_TOOL_ROUNDS):
            messages = [system_msg] + self.history[-12:]
            try:
                msg = self._call_llm(messages)
            except ValueError as ve:
                return str(ve)
            except requests.exceptions.ConnectionError:
                return "تعذر الاتصال بالخادم. تحقق من الإنترنت (لـ Groq) أو من تشغيل Ollama."
            except Exception as e:
                return f"حدث خطأ في الاتصال بالنموذج: {e}"

            tool_calls = msg.get("tool_calls")
            if not tool_calls:
                reply = (msg.get("content") or "").strip()
                self.history.append({"role": "assistant", "content": reply})
                return reply

            self.history.append(msg)
            for call in tool_calls:
                fn_name = call["function"]["name"]
                args = call["function"]["arguments"]
                if isinstance(args, str):
                    args = json.loads(args)
                result = execute_tool(fn_name, args)
                tool_msg = {"role": "tool", "content": result}
                if "id" in call:
                    tool_msg["tool_call_id"] = call["id"]
                self.history.append(tool_msg)

        return "استنفدت الحد الأقصى لمحاولات المعالجة لهذه المهمة. أعد صياغة الطلب بشكل أبسط."
