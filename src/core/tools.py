import json
import logging
from duckduckgo_search import DDGS
import yfinance as yf
from src.core.config import Config

logger = logging.getLogger("Tools")

class Tools:
    def __init__(self):
        self.config = Config()

    def web_search(self, query):
        """
        Performs a web search using DuckDuckGo.
        """
        try:
            results = DDGS().text(query, max_results=5)
            if results:
                return json.dumps(results)
            return "No results found."
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return f"Error performing search: {e}"

    def calculate_financial_metrics(self, ticker):
        """
        Calculates financial metrics using yfinance.
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info

            # Helper to safely get value or 0
            def get_val(key):
                return info.get(key, 0) if info.get(key) is not None else 0

            price = get_val('currentPrice')
            eps = get_val('trailingEps')
            pe = get_val('trailingPE')
            peg = get_val('pegRatio')
            roe = get_val('returnOnEquity')
            debt_to_equity = get_val('debtToEquity')
            free_cash_flow = get_val('freeCashflow')
            dividend_yield = get_val('dividendYield') * 100

            # Simple "Fair Value" estimation (Graham Number or similar - simplified here)
            # Fair Value = Sqrt(22.5 * EPS * BookValuePerShare)
            bvps = get_val('bookValue')
            fair_value = (22.5 * eps * bvps) ** 0.5 if (eps > 0 and bvps > 0) else 0

            margin_of_safety = ((fair_value - price) / fair_value) * 100 if fair_value > 0 else 0

            verdict = "Hold"
            if margin_of_safety > 30:
                verdict = "Buy (Undervalued)"
            elif margin_of_safety < -30:
                verdict = "Sell (Overvalued)"

            metrics = {
                "Ticker": ticker.upper(),
                "Company Name": info.get('longName', 'Unknown'),
                "Price": price,
                "EPS (TTM)": eps,
                "Growth % (5-10y)": get_val('earningsGrowth') * 100, # Approximation
                "ROE %": roe * 100,
                "Debt/Equity": debt_to_equity,
                "Free Cash Flow": free_cash_flow,
                "Fair Value": round(fair_value, 2),
                "Margin of Safety": f"{round(margin_of_safety, 2)}%",
                "Dividend Yield %": round(dividend_yield, 2),
                "PEG Ratio": peg,
                "Verdict": verdict
            }
            return json.dumps(metrics, indent=2)

        except Exception as e:
            logger.error(f"Finance calculation failed: {e}")
            return f"Error retrieving financial data: {e}"
