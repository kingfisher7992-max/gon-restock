import os
import re
import requests

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "ko-KR,ko;q=0.9",
}


def send(msg):
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("텔레그램 시크릿이 없습니다")
        return
    r = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat, "text": msg},
        timeout=20,
    )
    print("telegram:", r.status_code, r.text[:150])


def check(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
    except Exception as e:
        return "error", str(e)[:100]
    if r.status_code != 200:
        return "error", f"HTTP {r.status_code}"
    text = r.text
    m = re.search(r'productStatusType\\?"\s*:\s*\\?"(\w+)', text)
    if m:
        s = m.group(1).upper()
        if s == "SALE":
            return "in_stock", s
        if s == "OUTOFSTOCK":
            return "soldout", s
        return "unknown", s
    if "품절되었습니다" in text or "재입고 시 구매가 가능" in text:
        return "soldout", "text"
    return "unknown", "no marker"


def main():
    manual = os.environ.get("GITHUB_EVENT_NAME") != "schedule"
    with open("urls.txt", encoding="utf-8") as f:
        urls = [l.strip() for l in f if l.strip() and not l.startswith("#")]

    summary = []
    for url in urls:
        status, detail = check(url)
        print(f"[{status}] {url} ({detail})")
        summary.append(f"[{status}] {detail} {url}")
        if status == "in_stock":
            send(f"재입고 감지!\n{url}")

    if manual:
        send("연결 테스트 (수동/저장 시에만 발송)\n" + "\n".join(summary))


main()
