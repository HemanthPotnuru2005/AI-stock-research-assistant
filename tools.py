from dotenv import load_dotenv
import yfinance as yf
from langchain_core.tools import tool
from langchain_tavily import TavilySearch

load_dotenv()

@tool
def get_stock_info(ticker: str) -> dict:
    """
    Get company name, latest price, market cap, and trading volume for a stock or index.
    For Indian NSE stocks add '.NS' (e.g., 'RELIANCE.NS', 'TCS.NS').
    For Indian BSE stocks add '.BO' (e.g., 'RELIANCE.BO').
    For US/international stocks use standard tickers (e.g., 'AAPL', 'MSFT').
    For market indices use symbols like '^NSEI' (Nifty 50), '^BSESN' (Sensex), '^GSPC' (S&P 500).
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        price = info.get("currentPrice") or info.get("regularMarketPrice")
        volume = info.get("volume") or info.get("regularMarketVolume")

        return {
            "ticker": ticker.upper(),
            "company_name": info.get("shortName") or info.get("longName", "N/A"),
            "currency": info.get("currency", "N/A"),
            "latest_price": price if price is not None else "N/A",
            "market_cap": info.get("marketCap", "N/A"),
            "trading_volume": volume if volume is not None else "N/A",
        }
    except Exception as e:
        return {"error": f"Failed to fetch stock info for '{ticker}': {str(e)}"}


@tool
def get_dividends_and_splits(ticker: str) -> dict:
    """
    Get recent dividend payout history and stock split history for a stock.
    Use '.NS' for Indian NSE stocks (e.g., 'TCS.NS') and '.BO' for BSE stocks.
    Use standard tickers for US/international stocks (e.g., 'AAPL').
    """
    try:
        stock = yf.Ticker(ticker)
        dividends = stock.dividends
        splits = stock.splits

        if dividends is not None and not dividends.empty:
            recent_dividends = {
                str(date.date()): float(amount)
                for date, amount in dividends.tail(10).items()
                }
        else:
            recent_dividends = {}

        if splits is not None and not splits.empty:
            recent_splits = {
                str(date.date()): float(ratio)
                for date, ratio in splits.tail(10).items()
            }
        else:
            recent_splits = {}

        return {
            "ticker": ticker.upper(),
            "recent_dividends": recent_dividends if recent_dividends else "No dividend history found",
            "recent_splits": recent_splits if recent_splits else "No stock split history found",
        }
    except Exception as e:
        return {"error": f"Failed to fetch dividends/splits for '{ticker}': {str(e)}"}


@tool
def get_historical_price(ticker: str, period: str) -> dict:
    """
    Get historical price summary and total return for a stock or index over a time period.
    Valid periods: '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max'.
    Use '.NS' for Indian NSE stocks (e.g., 'RELIANCE.NS') and '^NSEI' / '^GSPC' for indices.
    """

    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)

        if hist.empty:
            return {"error": f"No historical data found for '{ticker}' with period '{period}'."}

        start_price = float(hist["Close"].iloc[0])
        end_price = float(hist["Close"].iloc[-1])
        total_return_pct = ((end_price - start_price) / start_price) * 100

        return {
            "ticker": ticker.upper(),
            "period": period,
            "start_date": str(hist.index[0].date()),
            "end_date": str(hist.index[-1].date()),
            "start_price": round(start_price, 2),
            "end_price": round(end_price, 2),
            "period_high": round(float(hist["High"].max()), 2),
            "period_low": round(float(hist["Low"].min()), 2),
            "total_return_percent": round(total_return_pct, 2),
        }
    except Exception as e:
        return {"error": f"Failed to fetch historical prices for '{ticker}': {str(e)}"}

@tool
def web_search(query: str) -> dict:
    """Search the web for real-time financial news, earnings announcements, and market events."""
    try:
        tavily = TavilySearch(max_results=5)
        return tavily.invoke({"query": query})
    except Exception as e:
        return {"error": f"Search failed: {str(e)}"}
    
# def web_search(query):
#     search = TavilySearch(max_results=5)
#     result = search.invoke({"query": query})

#     if result:
#         return result
#     else:
#         return "No search results found."


@tool
def calculate_roi(initial_investment: float, final_value: float) -> dict:
    """Calculate Return on Investment (ROI) percentage and net profit."""
    if initial_investment <= 0:
        return {"error": "Initial investment must be greater than 0."}

    net_profit = final_value - initial_investment
    roi_pct = (net_profit / initial_investment) * 100

    return {
        "initial_investment": round(initial_investment, 2),
        "final_value": round(final_value, 2),
        "net_profit": round(net_profit, 2),
        "roi_percent": round(roi_pct, 2),
    }


@tool
def calculate_cagr(start_value: float, end_value: float, years: float) -> dict:
    """Calculate Compound Annual Growth Rate (CAGR) percentage over a number of years."""
    if start_value <= 0 or years <= 0 or end_value < 0:
        return {"error": "start_value and years must be > 0, and end_value must be >= 0."}

    cagr = ((end_value / start_value) ** (1 / years) - 1) * 100

    return {
        "start_value": round(start_value, 2),
        "end_value": round(end_value, 2),
        "years": years,
        "cagr_percent": round(cagr, 2),
    }


@tool
def calculate_pnl(buy_price: float, sell_price: float, quantity: float) -> dict:
    """Calculate total Profit and Loss (P&L) and percentage return for a stock trade."""
    if buy_price <= 0 or quantity <= 0:
        return {"error": "buy_price and quantity must be greater than 0."}

    invested = buy_price * quantity
    current_value = sell_price * quantity
    pnl = current_value - invested
    pnl_pct = (pnl / invested) * 100

    return {
        "total_invested": round(invested, 2),
        "total_value": round(current_value, 2),
        "pnl": round(pnl, 2),
        "pnl_percent": round(pnl_pct, 2),
        "status": "Profit" if pnl > 0 else ("Loss" if pnl < 0 else "Break-even"),
    }


@tool
def calculate_compound_interest(
    principal: float,
    annual_rate_percent: float,
    years: float,
    compounds_per_year: int = 1,
) -> dict:
    """Calculate compound interest and final investment value.
    compounds_per_year: 1 for yearly, 4 for quarterly, 12 for monthly.
    """
    if principal <= 0 or years <= 0 or compounds_per_year <= 0:
        return {"error": "principal, years, and compounds_per_year must be greater than 0."}

    r = annual_rate_percent / 100
    final_amount = principal * (1 + r / compounds_per_year) ** (compounds_per_year * years)
    interest_earned = final_amount - principal

    return {
        "principal": round(principal, 2),
        "annual_rate_percent": annual_rate_percent,
        "years": years,
        "final_amount": round(final_amount, 2),
        "interest_earned": round(interest_earned, 2),
    }

@tool
def compare_to_benchmark(
    stock_ticker: str,
    benchmark_ticker: str = "^NSEI",
    period: str = "1y",
) -> dict:
    """Compare a stock's dividend-adjusted return against a benchmark index over a period.
    Common benchmarks: '^NSEI' (Nifty 50), '^BSESN' (Sensex), '^GSPC' (S&P 500).
    Valid periods: '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max'.
    """
    try:
        stock_hist = yf.Ticker(stock_ticker).history(period=period)
        bench_hist = yf.Ticker(benchmark_ticker).history(period=period)

        if stock_hist.empty or bench_hist.empty:
            return {"error": f"Could not fetch history for '{stock_ticker}' or '{benchmark_ticker}'."}

        stock_return = ((stock_hist["Close"].iloc[-1] - stock_hist["Close"].iloc[0]) / stock_hist["Close"].iloc[0]) * 100
        bench_return = ((bench_hist["Close"].iloc[-1] - bench_hist["Close"].iloc[0]) / bench_hist["Close"].iloc[0]) * 100
        diff = stock_return - bench_return

        return {
            "stock_ticker": stock_ticker.upper(),
            "benchmark_ticker": benchmark_ticker.upper(),
            "period": period,
            "stock_return_percent": round(float(stock_return), 2),
            "benchmark_return_percent": round(float(bench_return), 2),
            "outperformance_percent": round(float(diff), 2),
        }
    except Exception as e:
        return {"error": f"Benchmark comparison failed: {str(e)}"}


all_tools = [
    get_stock_info,
    get_dividends_and_splits,
    get_historical_price,
    web_search,
    calculate_roi,
    calculate_cagr,
    calculate_pnl,
    calculate_compound_interest,
    compare_to_benchmark,
]