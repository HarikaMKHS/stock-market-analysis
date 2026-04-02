import numpy as np
import yfinance as yf
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense


def train_and_predict(ticker="AAPL", future_days=14):

    # Fetch daily data (for future prediction)
    stock = yf.Ticker(ticker)
    df = stock.history(period="6mo", interval="1d")

    if df.empty:
        raise ValueError("No data found")

    data = df['Close'].values.reshape(-1, 1)

    # Scale data
    scaler = MinMaxScaler()
    scaled_data = scaler.fit_transform(data)

    # Create sequences
    X, y = [], []

    for i in range(60, len(scaled_data) - future_days):
        X.append(scaled_data[i-60:i])
        y.append(scaled_data[i + future_days])

    X = np.array(X)
    y = np.array(y)

    # Reshape for LSTM
    X = X.reshape(X.shape[0], X.shape[1], 1)

    # Build LSTM model
    model = Sequential()
    model.add(LSTM(50, return_sequences=True, input_shape=(60, 1)))
    model.add(LSTM(50))
    model.add(Dense(1))

    model.compile(optimizer='adam', loss='mean_squared_error')

    # Train
    model.fit(X, y, epochs=2, batch_size=32, verbose=0)

    # Predict
    last_60 = scaled_data[-60:]
    last_60 = last_60.reshape(1, 60, 1)

    prediction = model.predict(last_60)
    predicted_price = scaler.inverse_transform(prediction)

    return float(predicted_price[0][0])