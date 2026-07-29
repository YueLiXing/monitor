import requests


class Feeder:
    QUOTE_URL = "https://hq.sinajs.cn/list={codes}"
    KLINE_URL = "https://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData"
    TIMEOUT = 10
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Referer": "https://finance.sina.com.cn/",
    }

    def get_quote(self, code: str) -> dict:
        r = requests.get(
            self.QUOTE_URL.format(codes=code),
            headers=self.HEADERS,
            timeout=self.TIMEOUT,
        )
        r.raise_for_status()
        raw = r.text.strip()
        if not raw or '=""' in raw:
            raise ValueError(f"{code} 行情为空（可能停牌或代码错误）")
        payload = raw.split('"', 2)[1]
        parts = payload.split(",")
        if len(parts) < 32:
            raise ValueError(f"{code} 行情数据异常: {raw[:100]}")
        return {
            "code": code,
            "name": parts[0],
            "open": float(parts[1]),
            "prev_close": float(parts[2]),
            "price": float(parts[3]),
            "high": float(parts[4]),
            "low": float(parts[5]),
            "volume": int(float(parts[8])),
            "amount": float(parts[9]),
            "date": parts[30],
            "time": parts[31],
        }

    def get_daily_kline(self, code: str, count: int = 10) -> list[dict]:
        r = requests.get(
            self.KLINE_URL,
            params={"symbol": code, "scale": 240, "ma": "no", "datalen": count},
            headers=self.HEADERS,
            timeout=self.TIMEOUT,
        )
        r.raise_for_status()
        items = r.json() or []
        bars = []
        for it in items:
            bars.append({
                "date": it["day"],
                "open": float(it["open"]),
                "close": float(it["close"]),
                "high": float(it["high"]),
                "low": float(it["low"]),
                "volume": int(float(it["volume"])),
            })
        return bars
