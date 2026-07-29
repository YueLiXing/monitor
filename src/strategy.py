from abc import ABC, abstractmethod


class Strategy(ABC):
    name = "base"

    def __init__(self, code: str, notifier, **params):
        self.code = code
        self.notifier = notifier
        self.params = params

    @abstractmethod
    def on_snapshot(self, quote: dict, history: list[dict]) -> None:
        ...

    def reset(self) -> None:
        pass


class Ma5BreakStrategy(Strategy):
    name = "ma5_break"

    def __init__(self, code: str, notifier, threshold: float = 0.02, ma_period: int = 5):
        super().__init__(code, notifier, threshold=threshold, ma_period=ma_period)
        self.threshold = threshold
        self.ma_period = ma_period
        self._triggered_date: str | None = None

    def reset(self) -> None:
        self._triggered_date = None

    def on_snapshot(self, quote: dict, history: list[dict]) -> None:
        period = self.ma_period
        if len(history) < period - 1:
            return

        closes = [bar["close"] for bar in history[-(period - 1):]]
        ma = (sum(closes) + quote["price"]) / period
        price = quote["price"]

        today = history[-1]["date"] if history else "?"
        status = "✓已触发" if self._triggered_date == today else "·待命"
        print(
            f"[{self.code} {quote['name']}] 价格={price:.2f}  "
            f"MA{period}={ma:.2f} 偏离={(price / ma - 1) * 100:+.2f}%  {status}",
            flush=True,
        )

        if price > ma * (1 + self.threshold) and self._triggered_date != today:
            self._triggered_date = today
            self.notifier.send(
                self.code,
                quote["name"],
                title=f"突破 MA{period}",
                message=f"价格 {price:.2f} > MA{period} {ma:.2f}（{(price / ma - 1) * 100:+.2f}%）",
            )


STRATEGIES: dict[str, type[Strategy]] = {
    "ma5_break": Ma5BreakStrategy,
}


def build_strategy(name: str, code: str, notifier, **params) -> Strategy:
    cls = STRATEGIES.get(name)
    if not cls:
        raise ValueError(f"未知策略: {name}，可选: {list(STRATEGIES)}")
    return cls(code, notifier, **params)
