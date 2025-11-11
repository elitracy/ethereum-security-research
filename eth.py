import os
from dotenv import load_dotenv
import requests
import json


def get_data(start_date: str, end_date: str, file_name: str):
    load_dotenv()
    API_TOKEN = os.getenv('API_TOKEN')

    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Token ' + API_TOKEN
    }
    params = {
        'tickers': 'ethusd',
        'startDate': start_date,
        'endDate': end_date,
        'resampleFreq': '30min'
    }
    requestResponse = requests.get(
        "https://api.tiingo.com/tiingo/crypto/prices", params=params, headers=headers)
    with open(file_name + ".json", "w") as file:
        json.dump(requestResponse.json(), file)


def read_data(file_name: str):
    with open(file_name + ".json", "r") as file:
        return json.load(file)


def get_stats(data: list):
    avg = sum(data) / len(data)
    std_dev = (sum([(avg - x)**2 for x in data]) / len(data)) ** 0.5
    return (avg, std_dev)


if __name__ == "__main__":
    # get_data('2022-08-15', '2022-10-15', 'eth_data_historic') # data 1 month before and after merge
    historic_data = read_data('eth_data_historic')[0]['priceData']
    prices = [entry['open'] for entry in historic_data]
    trades = [entry['tradesDone'] for entry in historic_data]
    print(get_stats(prices))
    print(get_stats(trades))
