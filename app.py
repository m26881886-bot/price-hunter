import threading, time, requests
from flask import Flask, render_template

app = Flask(__name__)
HOT_DEALS = []
LAST_SCAN = "Запуск..."

def scan_prices():
    global HOT_DEALS, LAST_SCAN
    while True:
        try:
            base = "https://cheapshark.com"
            url = base + "/api/1.0/deals?storeID=1&upperPrice=15&pageSize=30"
            data = requests.get(url, timeout=10).json()
            found = []
            for item in data:
                discount = float(item.get("savings", 0))
                if discount >= 75:
                    found.append({
                        "title": item.get("title"),
                        "old_price": item.get("normalPrice"),
                        "new_price": item.get("salePrice"),
                        "discount": round(discount),
                        "thumb": item.get("thumb"),
                        "link": base + "/redirect?dealID=" + str(item.get("dealID"))
                    })
            HOT_DEALS = sorted(found, key=lambda x: x["discount"], reverse=True)
            LAST_SCAN = time.strftime("%H:%M:%S")
        except Exception as e:
            LAST_SCAN = f"Ошибка: {e}"
        time.sleep(60)

@app.route("/")
def index():
    return render_template("index.html", deals=HOT_DEALS, last_scan=LAST_SCAN)

if __name__ == "__main__":
    threading.Thread(target=scan_prices, daemon=True).start()
    app.run(host="0.0.0.0", port=5000)
