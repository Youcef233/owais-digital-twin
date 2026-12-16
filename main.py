import argparse
import time
import requests
from config import TELEGRAM_BOT_TOKEN, ALLOWED_TELEGRAM_ID
from memory import init_db
from agent import DigitalTwinAgent


def run_cli():
    agent = DigitalTwinAgent()
    print("أويس v2 (33 سنة) جاهز للعمل. اكتب 'خروج' للإنهاء.\n")
    while True:
        try:
            user_input = input("أنت: ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if user_input.lower() in ["خروج", "exit", "quit"]:
            break
        if not user_input:
            continue
        reply = agent.ask(user_input)
        print(f"\nأويس: {reply}\n")


def run_telegram():
    if not TELEGRAM_BOT_TOKEN:
        print("يرجى ضبط متغير البيئة TELEGRAM_BOT_TOKEN أولاً.")
        return

    base_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
    agent = DigitalTwinAgent()
    offset = 0
    print("بوت أويس على تيليغرام يعمل الآن...")

    while True:
        try:
            resp = requests.get(
                f"{base_url}/getUpdates",
                params={"offset": offset, "timeout": 30},
                timeout=35,
            ).json()

            for update in resp.get("result", []):
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                chat_id = str(msg.get("chat", {}).get("id", ""))
                text = msg.get("text", "").strip()
                if not chat_id or not text:
                    continue

                if ALLOWED_TELEGRAM_ID and chat_id != str(ALLOWED_TELEGRAM_ID):
                    requests.post(
                        f"{base_url}/sendMessage",
                        json={"chat_id": chat_id, "text": "عذراً، هذا التوأم الرقمي مخصص لمالكه فقط."},
                    )
                    continue

                requests.post(f"{base_url}/sendChatAction", json={"chat_id": chat_id, "action": "typing"})
                reply = agent.ask(text)
                for chunk in [reply[i : i + 4000] for i in range(0, len(reply), 4000)]:
                    requests.post(f"{base_url}/sendMessage", json={"chat_id": chat_id, "text": chunk})

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"خطأ في حلقة تيليغرام: {e}")
            time.sleep(3)


if __name__ == "__main__":
    init_db()
    parser = argparse.ArgumentParser(description="Digital Twin 33 v2")
    parser.add_argument("--telegram", action="store_true", help="تشغيل كبوت تيليغرام")
    args = parser.parse_args()

    if args.telegram:
        run_telegram()
    else:
        run_cli()
