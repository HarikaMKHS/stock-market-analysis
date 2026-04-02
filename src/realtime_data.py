import yfinance as yf

def get_live_data(ticker="RELIANCE.NS"):
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period="1d", interval="1m")
        
        if df.empty:
            print("⚠️ No data received. Check ticker or network.")
        
        return df
    
    except Exception as e:
        print("Error fetching data:", e)
        return None


if __name__ == "__main__":
    data = get_live_data("RELIANCE.NS")
    print(data.tail())