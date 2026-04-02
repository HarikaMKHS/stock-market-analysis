from realtime_data import get_live_data
from preprocessing import preprocess_realtime_data, create_sequences

df = get_live_data("AAPL")

scaled_data, scaler = preprocess_realtime_data(df)

X = create_sequences(scaled_data)

print("Shape of X:", X.shape)