import os
from typing import Self

from dotenv import load_dotenv
from influxdb_client import InfluxDBClient
from influxdb_client.client.write_api import SYNCHRONOUS

load_dotenv()


class InfluxClient:
    """Singleton InfluxDB client für das gesamte Projekt."""

    _instance: "InfluxClient | None" = None
    _client: InfluxDBClient | None = None
    _write_api = None
    _query_api = None

    def __new__(cls) -> Self:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._url = os.getenv("INFLUX_URL", "http://localhost:8086")
            cls._instance._token = os.getenv("INFLUX_TOKEN", "")
            cls._instance._org = os.getenv("INFLUX_ORG", "blitzscraper")
            cls._instance._bucket = os.getenv("INFLUX_BUCKET", "blitz")
            cls._instance._connect()
        return cls._instance

    def _connect(self) -> None:
        self._client = InfluxDBClient(
            url=self._url,
            token=self._token,
            org=self._org,
        )
        self._write_api = self._client.write_api(write_options=SYNCHRONOUS)
        self._query_api = self._client.query_api()

    @property
    def write_api(self):
        return self._write_api

    @property
    def query_api(self):
        return self._query_api

    @property
    def bucket(self) -> str:
        return self._bucket

    @property
    def org(self) -> str:
        return self._org

    def close(self) -> None:
        if self._client:
            self._client.close()
            InfluxClient._instance = None
            InfluxClient._client = None
