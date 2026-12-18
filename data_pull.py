import yfinance as yf
import pandas as pd
import logging
import os
from datetime import datetime

# Set up logging
logging.basicConfig(
    filename='global_indices_data_pull.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Define the indices and their Yahoo Finance ticker symbols
indices = {
    'S&P 500': {'ticker': '^GSPC'},
    'FTSE 100': {'ticker': '^FTSE'},
    'DAX': {'ticker': '^GDAXI'},
    'CAC 40': {'ticker': '^FCHI'},
    'Nikkei 225': {'ticker': '^N225'},
    'Hang Seng': {'ticker': '^HSI'},
    'Nasdaq 100': {'ticker': '^NDX'},
    'STOXX 50': {'ticker': '^STOXX50E'},
    'S&P/ASX 20': {'ticker': '^AXJO'},  # Note: Using S&P/ASX 200 as proxy
    'CSI 300': {'ticker': '000300.SS'},
    'NSE NIFTY 50': {'ticker': '^NSEI'},
    'Índice Bovespa': {'ticker': '^BVSP'},
    'Tadawul All Shares Index': {'ticker': '^TASI.SR'}
}

def fetch_index_data(ticker, start_date, end_date):
    """Fetch historical data for a given index ticker."""
    try:
        # Ensure dates are in the correct format (date only, no time)
        start_date = start_date.strftime('%Y-%m-%d')
        end_date = end_date.strftime('%Y-%m-%d')
        
        # Download historical data
        df = yf.download(ticker, start=start_date, end=end_date, progress=False)
        if df.empty:
            logging.warning(f"No data retrieved for {ticker} between {start_date} and {end_date}")
            return None
        return df
    except Exception as e:
        logging.error(f"Error fetching data for {ticker}: {str(e)}")
        return None

def main():
    # Define output directory
    output_dir = r'C:\Hossein\Yahoo-Finance-PowerBI-project\global_indices_historical_csv'
    
    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        logging.info(f"Created output directory: {output_dir}")
    
    # Define file path
    historical_file = os.path.join(output_dir, 'global_indices_historical.csv')
    
    # Print current working directory for debugging
    print(f"Current working directory: {os.getcwd()}")
    print(f"CSV files will be saved to: {output_dir}")
    logging.info(f"Current working directory: {os.getcwd()}")
    logging.info(f"CSV files will be saved to: {output_dir}")
    
    # Define fixed start date and dynamic end date (today)
    start_date = datetime(2023, 1, 1)
    end_date = datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)  # Use today's date, strip time
    
    # Initialize list to store all rows
    all_data = []
    
    # Fetch data for each index and collect rows
    for index_name, info in indices.items():
        ticker = info['ticker']
        logging.info(f"Fetching data for {index_name} ({ticker})")
        
        # Fetch historical data
        df = fetch_index_data(ticker, start_date, end_date)
        if df is not None:
            # Add each row with Index name
            for date, row in df.iterrows():
                # Extract scalar values from Series, handle NaN with pandas
                try:
                    open_value = float(row['Open'].item()) if not pd.isna(row['Open'].item()) else 0.0
                    high_value = float(row['High'].item()) if not pd.isna(row['High'].item()) else 0.0
                    low_value = float(row['Low'].item()) if not pd.isna(row['Low'].item()) else 0.0
                    close_value = float(row['Close'].item()) if not pd.isna(row['Close'].item()) else 0.0
                    volume_value = int(row['Volume'].item()) if not pd.isna(row['Volume'].item()) else 0
                except ValueError as e:
                    logging.error(f"ValueError converting data for {index_name} on {date}: {str(e)}")
                    open_value, high_value, low_value, close_value, volume_value = 0.0, 0.0, 0.0, 0.0, 0
                
                all_data.append({
                    'Date': date,
                    'Index': index_name,
                    'Open': f"{open_value:.2f}",
                    'High': f"{high_value:.2f}",
                    'Low': f"{low_value:.2f}",
                    'Close': f"{close_value:.2f}",
                    'Volume': volume_value
                })
        else:
            logging.warning(f"Skipping {index_name} due to missing historical data")
    
    # Create DataFrame from all data and sort by Date
    if all_data:
        combined_historical = pd.DataFrame(all_data)
        # Sort by Date to ensure chronological order
        combined_historical = combined_historical.sort_values('Date')
        
        # Debug: Print the first few rows to verify structure
        print("Debug: First 5 rows of combined_historical:")
        print(combined_historical.head().to_string())
        
        # Save historical data to CSV
        combined_historical.to_csv(historical_file, index=False)
        logging.info(f"Historical data saved to {historical_file}")
    else:
        logging.error("No historical data was fetched for any index")
    
    # Verify file creation
    if os.path.exists(historical_file):
        logging.info(f"File {historical_file} created successfully with size {os.path.getsize(historical_file)} bytes")
        print(f"File created: {historical_file}")
    else:
        logging.error(f"File {historical_file} was not created")
        print(f"Warning: File {historical_file} was not created")

if __name__ == "__main__":
    main()