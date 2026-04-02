import numpy as np
from sklearn.preprocessing import MinMaxScaler

def preprocess_realtime_data(df):
    """
    Convert real-time stock data into scaled format
    """
    close_prices = df['Close'].values.reshape(-1, 1)
    
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_data = scaler.fit_transform(close_prices)
    
    return scaled_data, scaler


def create_sequences(data, time_step=60):
    """
    Create sequences for time series prediction
    """
    X = []
    
    for i in range(len(data) - time_step):
        X.append(data[i:i + time_step])
    
    return np.array(X)