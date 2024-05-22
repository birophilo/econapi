import os
from datetime import datetime

import requests
from pymongo import MongoClient

from db.crud import get_one_or_create
from db.database import save_datapoint, get_db
from db.models import Datapoint


DB_PATH = "mongodb://localhost:27017"

BASE_URL = "https://api.worldbank.org/v2/country/all/indicator/"

SERIES_DESCRIPTION = {
    "NY.GDP.MKTP.CD": "GDP (current US$)"
}

SERIES_READABLE = {
    "GDP_current_USD": "NY.GDP.MKTP.CD"
}


class WorldBankClient:

    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url

    def get_cross_country_series(self, series_name: str, date: str, page: int = 1):

        url = os.path.join(self.base_url, SERIES_READABLE[series_name])

        params = {
            "format": "json",
            "date": date,
            "page": page,
        }

        resp = requests.get(url, params=params)
        resp.raise_for_status()

        return resp


class MongoDatabaseClient:

    def __init__(self):
        client = MongoClient(DB_PATH)

        econ_db = client["econ_db"]
        self.world_bank_data = econ_db["world_bank_data"]
        self.data_series = econ_db["data_series"]

    def create_one_raw_data(self, data):
        self.world_bank_data.insert_one(data)


def convert_world_bank_cross_country_raw_data_to_data_series(data: dict):
    # date just includes 4-digit year here, converted into the first day of the year.
    # perhaps should be last day of the year?

    year_dt = datetime(int(data['date']), 1, 1)

    indicator_id = data['indicator']['id']

    return {
        "id": f"{indicator_id}-{data['country']['id']}",  # series_id
        "name": f"{SERIES_DESCRIPTION[indicator_id]} - {data['country']['value']}",
        "datetime": year_dt,
        "value": data['value'],
    }


def fetch_and_save_data():
    api_client = WorldBankClient()

    session = next(get_db())

    page = 1
    resp = api_client.get_cross_country_series("GDP_current_USD", 2021, page)

    metadata = resp.json()[0]
    data_list = resp.json()[1]

    page = metadata['page']
    pages = metadata['pages']

    for data_item in data_list:
        print(data_item)
        datapoint = convert_world_bank_cross_country_raw_data_to_data_series(data_item)
        get_one_or_create(session, Datapoint, **datapoint)

    while page <= pages:

        resp = api_client.get_cross_country_series("GDP_current_USD", 2021, page)

        metadata = resp.json()[0]
        data_list = resp.json()[1]

        for data_item in data_list:
            print(data_item)
            datapoint = convert_world_bank_cross_country_raw_data_to_data_series(data_item)
            get_one_or_create(session, Datapoint, **datapoint)

        page += 1
