import json
from typing import List, Dict
import requests
from config import OLLAMA_CHAT_URL, CHAT_MODEL, PERSONA_PROMPT, MAX_TOOL_ROUNDS
from memory import get_context_snapshot
from tools import TOOLS_SCHEMA, execute_tool


class DigitalTwinAgent:
    def __init__(self):
        self.history: List[Dict] = []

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
                msg = resp.json().get("message", {})
            except requests.exceptions.ConnectionError:
                return "تعذر الاتصال بـ Ollama. تأكد من تشغيله على جهازك أولاً."
            except Exception as e:
                return f"حدث خطأ في الاتصال بالنموذج: {e}"

            tool_calls = msg.get("tool_calls")
            if not tool_calls:
                reply = msg.get("content", "").strip()
                self.history.append({"role": "assistant", "content": reply})
                return reply

            self.history.append(msg)
            for call in tool_calls:
                fn_name = call["function"]["name"]
                args = call["function"]["arguments"]
                if isinstance(args, str):
                    args = json.loads(args)
                result = execute_tool(fn_name, args)
                self.history.append({"role": "tool", "content": result})

        return "استنفدت الحد الأقصى لمحاولات المعالجة لهذه المهمة. أعد صياغة الطلب بشكل أبسط."
