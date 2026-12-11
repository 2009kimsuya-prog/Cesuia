import os, sys, json
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

orders = []


def log(msg, history=[]):
    history.append(msg)
    print("%s. %s" % (len(history), msg))


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/style.css":
            f = open("style.css", encoding="utf-8")
            body = f.read()
            f.close()
            t = "text/css"
        else:
            f = open("index.html", encoding="utf-8")
            body = f.read().replace("{result}", "")
            f.close()
            t = "text/html"
        self.send_response(200)
        self.send_header("Content-Type", t + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def do_POST(self):
        global orders
        n = int(self.headers.get("Content-Length", 0))
        data = parse_qs(self.rfile.read(n).decode("utf-8"))
        w = data.get("weight", [""])[0]
        d = data.get("distance", [""])[0]
        tariff = data.get("tariff", [""])[0]
        promo = data.get("promo", [""])[0]
        res = ""
        price = 0
        try:
            w = float(w.replace(",", "."))
            d = float(d.replace(",", "."))
        except:
            res = "Ошибка: введите числа"
        if res == "":
            if not (w > 0 and w <= 50):
                res = "Ошибка: вес должен быть от 0 до 50 кг"
            elif not (d > 0 and d <= 1000):
                res = "Ошибка: расстояние должно быть от 0 до 1000 км"
            else:
                if tariff == "standard":
                    price = 500 + d * 20 + w * 50
                    if w > 20:
                        price = price + 1000
                    if promo == "SALE10":
                        price = price - price * 0.1
                elif tariff == "express":
                    price = 1000 + d * 35 + w * 70
                    if w > 20:
                        price = price + 1000
                    if promo == "SALE10":
                        price = price - price * 0.1
                elif tariff == "night":
                    price = 800 + d * 30 + w * 60
                    if w > 20:
                        price = price + 1000
                    if promo == "SALE10":
                        price = price - price * 0.1
                elif tariff == "pickup":
                    price = 0
                else:
                    res = "Ошибка: неизвестный тариф"
                if res == "":
                    orders.append({"weight": w, "distance": d, "tariff": tariff, "price": price})
                    f = open("orders.json", "w", encoding="utf-8")
                    f.write(json.dumps(orders))
                    f.close()
                    res = "Стоимость: %.2f тг" % price
        log(res)
        f = open("index.html", encoding="utf-8")
        page = f.read().replace("{result}", escape(res))
        f.close()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))


if __name__ == "__main__":
    print("http://localhost:8000")
    HTTPServer(("127.0.0.1", 8000), H).serve_forever()
