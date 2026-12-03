"""Gửi thử một tin nhắn Teams 1:1 bằng tài khoản service trong .env.

Cách dùng (chạy tại thư mục gốc repo):
    python send_test.py                               # gửi "helo" cho truongtd3@pgbank.com.vn
    python send_test.py user@pgbank.com.vn "noi dung"
"""
import logging
import sys

from config import Config
from services.graph_service import GraphService
from services.teams_activity_service import TeamsActivityService

DEFAULT_TARGET = "truongtd3@pgbank.com.vn"
DEFAULT_MESSAGE = "helo"


def main():
    # Console Windows mặc định không in được emoji trong log
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    target = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_TARGET
    message = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_MESSAGE

    missing = [
        name
        for name in (
            "AZURE_TENANT_ID",
            "AZURE_CLIENT_ID",
            "AZURE_CLIENT_SECRET",
            "SERVICE_ACCOUNT_EMAIL",
            "SERVICE_ACCOUNT_PASSWORD",
        )
        if not getattr(Config, name)
    ]
    if missing:
        print(f"Thiếu biến trong .env: {', '.join(missing)}")
        return 1

    print(f"Người gửi : {Config.SERVICE_ACCOUNT_EMAIL}")
    print(f"Người nhận: {target}")
    print(f"Nội dung  : {message}")

    try:
        user = GraphService.find_user(target)
        if not user:
            print(f"Không tìm thấy user '{target}' trong Entra ID.")
            return 1
        print(f"Tìm thấy  : {user.get('displayName')} ({user.get('id')})")

        result = TeamsActivityService.send_activity_notification(
            user_id=user["id"], message_text=message
        )
    except Exception as e:
        print(f"\nGỬI THẤT BẠI: {e}")
        return 1

    print(f"\nGỬI THÀNH CÔNG: {result['message']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
