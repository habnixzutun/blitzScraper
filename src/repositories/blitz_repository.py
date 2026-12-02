from influxdb_client import Point, WritePrecision

from src.database.client import InfluxClient


class BlitzRepository:
    """Repository für Blitz-Messungen in InfluxDB.

    Messungen werden als einzelne Points geschrieben mit:
    - Tags: lat, lon (für Geo-Filter und Indexierung)
    - Fields: alle numerischen Messwerte + signale als JSON
    """

    def __init__(self) -> None:
        self._client = InfluxClient()

    def add_measurement(self, data: dict) -> None:
        """Schreibt eine Blitz-Messung inkl. Signale nach InfluxDB.

        Erwartetes Format:
        {
            "time": 1763940098040551000,  # Nanosekunden Unix Timestamp
            "lat": 17.97, "lon": -86.56, "alt": 0,
            "pol": 0, "mds": 6870, "mcg": 154,
            "status": 0, "region": 5, "delay": 7.1,
            "lonc": 0, "latc": 0,
            "sig": [
                {"sta": 1955, "time": 4016475, "lat": 26.97, ...}
            ]
        }
        """
        ts_ns = data.get("time", 0)
        ts_seconds = ts_ns / 1_000_000_000  # InfluxDB expects seconds

        # Haupt-Messung
        point = (
            Point("blitz")
            .tag("lat", str(data.get("lat", 0)))
            .tag("lon", str(data.get("lon", 0)))
            .field("alt", int(data.get("alt", 0)))
            .field("pol", int(data.get("pol", 0)))
            .field("mds", int(data.get("mds", 0)))
            .field("mcg", int(data.get("mcg", 0)))
            .field("status", int(data.get("status", 0)))
            .field("region", int(data.get("region", 0)))
            .field("delay", float(data.get("delay", 0)))
            .field("lonc", float(data.get("lonc", 0)))
            .field("latc", float(data.get("latc", 0)))
            .field("signal_count", len(data.get("sig", [])))
            .time(int(ts_seconds), WritePrecision.S)
        )

        self._client.write_api.write(
            bucket=self._client.bucket,
            org=self._client.org,
            record=point,
        )

        # Signale als separate Points (gleicher Timestamp)
        signals = data.get("sig", [])
        if signals:
            signal_points = []
            for sig in signals:
                sig_point = (
                    Point("signal")
                    .tag("lat", str(sig.get("lat", 0)))
                    .tag("lon", str(sig.get("lon", 0)))
                    .field("sta", int(sig.get("sta", 0)))
                    .field("alt", int(sig.get("alt", 0)))
                    .field("status", int(sig.get("status", 0)))
                    .field("sig_time", int(sig.get("time", 0)))
                    .time(int(ts_seconds), WritePrecision.S)
                )
                signal_points.append(sig_point)

            self._client.write_api.write(
                bucket=self._client.bucket,
                org=self._client.org,
                record=signal_points,
            )

    def get_measurement_count(self) -> int:
        """Gibt die Gesamtzahl der Blitz-Messungen zurück."""
        query = f'''
        from(bucket: "{self._client.bucket}")
          |> range(start: 0)
          |> filter(fn: (r) => r._measurement == "blitz")
          |> count()
        '''
        result = self._client.query_api.query(query, org=self._client.org)
        total = 0
        for table in result:
            for record in table.records:
                total += record.get_value()
        return total

    def get_measurements_by_region(self, region: int, hours: int = 24) -> list[dict]:
        """Holt alle Messungen einer Region der letzten X Stunden."""
        query = f'''
        from(bucket: "{self._client.bucket}")
          |> range(start: -{hours}h)
          |> filter(fn: (r) => r._measurement == "blitz")
          |> filter(fn: (r) => r.region == {region})
        '''
        result = self._client.query_api.query(query, org=self._client.org)
        return [
            {
                "time": record.get_time(),
                "lat": record.values.get("lat"),
                "lon": record.values.get("lon"),
                "alt": record.get_field().get_value() if record.get_field() == "alt" else None,
                "region": record.values.get("region"),
            }
            for table in result
            for record in table.records
        ]

    def get_recent_measurements(self, hours: int = 1, limit: int = 100) -> list[dict]:
        """Holt die letzten N Messungen."""
        query = f'''
        from(bucket: "{self._client.bucket}")
          |> range(start: -{hours}h)
          |> filter(fn: (r) => r._measurement == "blitz")
          |> limit(n: {limit})
        '''
        result = self._client.query_api.query(query, org=self._client.org)
        return [
            {
                "time": record.get_time(),
                "lat": record.values.get("lat"),
                "lon": record.values.get("lon"),
                "alt": record.values.get("alt"),
                "pol": record.values.get("pol"),
                "mds": record.values.get("mds"),
                "mcg": record.values.get("mcg"),
                "region": record.values.get("region"),
                "delay": record.values.get("delay"),
            }
            for table in result
            for record in table.records
        ]

    def get_database_size_mb(self) -> float:
        """Schätzt die Datengröße basierend auf der Retention-Periode."""
        query = f'''
        from(bucket: "{self._client.bucket}")
          |> range(start: -30d)
          |> filter(fn: (r) => r._measurement == "blitz")
          |> count()
        '''
        result = self._client.query_api.query(query, org=self._client.org)
        total = 0
        for table in result:
            for record in table.records:
                total += record.get_value()
        # Schätzung: ~200 bytes pro Point (InfluxDB Kompression)
        return round(total * 200 / (1024 * 1024), 2)

    def check_connection(self) -> bool:
        """Prüft die Verbindung zur InfluxDB."""
        try:
            health = self._client._client.health()
            return health.status == "pass"
        except (ConnectionError, OSError):
            return False
