from flask import Flask, jsonify, request
from flask_cors import CORS
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import time

app = Flask(__name__)
CORS(app)

options = Options()
options.add_argument("--headless")  # مرورگر بدون باز شدن پنجره
driver = webdriver.Chrome(options=options)

gold_certificate_url = "https://rahavard365.com/asset/27501/%D8%B4%D9%85%D8%B4-%D8%B7%D9%84%D8%A7"
gold_bar_url = "https://rahavard365.com/asset/42309/%D8%B4%D9%85%D8%B4-%D8%B7%D9%84%D8%A7%DB%8C-%D8%AE%D8%A7%D9%85-%D8%AA%D8%AD%D9%88%DB%8C%D9%84-%D8%A7%D8%B1%D8%AF%DB%8C%D8%A8%D9%87%D8%B4%D8%AA-05"

def get_gold_price(url):
    try:
        driver.get(url)
        time.sleep(5)
        soup = BeautifulSoup(driver.page_source, "html.parser")
        price_div = soup.select_one("div.AssetIndexHeader_price__o2YXg div.NumberHandler__price")

        if price_div:
            price_text = price_div.text.strip()
            cleaned = (
                price_text.replace(",", "")
                .replace("٬", "")
                .replace("ريال", "")
                .replace("ریال", "")
                .replace(" ", "")
            )
            return int(cleaned)
        return None
    except Exception as e:
        print("⚠️ خطا در دریافت قیمت:", e)
        return None

@app.route("/api/calculate", methods=["POST"])
def calculate_profit():
    try:
        data = request.get_json()
        d = float(data.get("vaghe_tazmin", 0))
        e = float(data.get("nerkh_rozane", 0))
        f = float(data.get("fasele_ta_sarresid", 0))

        gold_certificate = get_gold_price(gold_certificate_url)
        gold_bar = get_gold_price(gold_bar_url)

        if not gold_certificate or not gold_bar:
            return jsonify({"error": "قیمت دریافت نشد"}), 500

        a = gold_certificate
        b = gold_bar

        # فرمول‌ها
        c = ((a / b) - 1) * b
        G = (d * e * f) / 100
        x = (c - G) / b * 100
        monthly_profit = (x / f) * 30

        return jsonify({
            "gold_certificate": a,
            "gold_bar": b,
            "sood_kol": round(x, 2),
            "sood_mahane": round(monthly_profit, 2)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/gold")
def get_prices():
    gold_certificate = get_gold_price(gold_certificate_url)
    gold_bar = get_gold_price(gold_bar_url)
    return jsonify({
        "gold_certificate": gold_certificate,
        "gold_bar": gold_bar
    })
@app.route("/")
def home():
    return "سرور در حال اجراست ✅ برای دریافت داده برو به /api/gold"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)




