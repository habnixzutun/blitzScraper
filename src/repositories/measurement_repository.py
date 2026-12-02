from sqlalchemy import text
from sqlalchemy.orm import joinedload

from src.database.engine import SessionLocal
from src.models import Measurement, Signal


class MeasurementRepository:
    def __init__(self):
        self.Session = SessionLocal

    def _to_dict(self, measurement: Measurement) -> dict:
        """Wandelt ein Measurement-Objekt in ein Dictionary um."""
        if not measurement:
            return None
        data = {c.name: getattr(measurement, c.name) for c in measurement.__table__.columns}
        data['signals'] = [
            {c.name: getattr(signal, c.name) for c in signal.__table__.columns}
            for signal in measurement.signals
        ]
        return data

    def initialize(self):
        """Erstellt die Tabellen basierend auf den Klassen, falls sie nicht existieren."""
        from src.database.engine import Base, engine
        Base.metadata.create_all(engine)
        print("Datenbank initialisiert. Tabellen sind bereit.")

    def clear(self):
        """Leert alle Daten aus den Tabellen."""
        with self.Session() as session:
            session.query(Signal).delete()
            session.query(Measurement).delete()
            session.commit()
        print("Alle Tabellen wurden geleert.")

    def add_row(self, data: dict) -> int:
        """Fügt einen neuen Datensatz als Objekt hinzu."""
        new_measurement = Measurement(
            time=data["time"], lat=data["lat"], lon=data["lon"], alt=data["alt"],
            pol=data["pol"], mds=data["mds"], mcg=data["mcg"], status=data["status"],
            region=data["region"], delay=data["delay"], lonc=data["lonc"], latc=data["latc"]
        )

        if data.get("sig"):
            for s_data in data["sig"]:
                signal_obj = Signal(
                    sta=s_data["sta"], time=s_data["time"], lat=s_data["lat"],
                    lon=s_data["lon"], alt=s_data["alt"], status=s_data["status"]
                )
                new_measurement.signals.append(signal_obj)

        with self.Session() as session:
            session.add(new_measurement)
            session.commit()
            print(f"Datensatz mit ID {new_measurement.id} wurde hinzugefügt.")
            return new_measurement.id

    def remove_row(self, measurement_id: int):
        """Entfernt einen Datensatz anhand seiner ID."""
        with self.Session() as session:
            measurement_to_delete = session.get(Measurement, measurement_id)
            if measurement_to_delete:
                session.delete(measurement_to_delete)
                session.commit()
                print(f"Datensatz mit ID {measurement_id} wurde entfernt.")
            else:
                print(f"Datensatz mit ID {measurement_id} nicht gefunden.")

    def get_row_by_id(self, measurement_id: int) -> dict:
        """Holt einen einzelnen Datensatz anhand seiner ID, inklusive der zugehörigen Signale."""
        with self.Session() as session:
            measurement = session.query(Measurement).options(joinedload(Measurement.signals)).get(measurement_id)
            return self._to_dict(measurement)

    def get_all_rows(self) -> list[dict]:
        """Holt alle Datensätze, inklusive der zugehörigen Signale."""
        with self.Session() as session:
            measurements = session.query(Measurement).options(joinedload(Measurement.signals)).all()
            return [self._to_dict(m) for m in measurements]

    def get_row_count(self) -> int:
        """Gibt die Gesamtzahl der Einträge in der 'measurements'-Tabelle zurück."""
        with self.Session() as session:
            count = session.query(Measurement).count()
        return count

    def get_database_size(self, pretty: bool = False) -> str | float:
        """Gibt die Größe der Datenbank zurück."""
        from src.database.engine import engine
        with self.Session() as session:
            db_name = engine.url.database

            if pretty:
                sql = text("SELECT pg_size_pretty(pg_database_size(:db_name))")
            else:
                sql = text("SELECT pg_database_size(:db_name) / (1024 * 1024.0)")

            result = session.execute(sql, {"db_name": db_name})
            size = result.scalar_one()

        return size

    def check_schema_exists(self) -> bool:
        """Prüft ob das Schema (Tabellen und Beziehungen) vorhanden ist."""
        from sqlalchemy import inspect

        from src.database.engine import engine
        inspector = inspect(engine)

        table_names = inspector.get_table_names()
        if 'measurements' not in table_names or 'signals' not in table_names:
            print("Info: Mindestens eine der Tabellen ('measurements', 'signals') fehlt.")
            return False

        foreign_keys = inspector.get_foreign_keys('signals')
        for fk in foreign_keys:
            if fk['referred_table'] == 'measurements' and 'measurement_id' in fk['constrained_columns']:
                print("Info: Schema (Tabellen und Beziehung) ist vollständig vorhanden.")
                return True

        print("Info: Tabellen existieren, aber die Fremdschlüsselbeziehung fehlt.")
        return False
