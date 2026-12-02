from sqlalchemy import (
    BigInteger,
    Column,
    Float,
    ForeignKey,
    Integer,
    create_engine,
    inspect,
    text,
)
from sqlalchemy.orm import declarative_base, joinedload, relationship, sessionmaker

# Basisklasse für unsere ORM-Modelle
Base = declarative_base()


# Definition der 'measurements'-Tabelle als Python-Klasse
class Measurement(Base):
    __tablename__ = 'measurements'

    id = Column(Integer, primary_key=True)
    time = Column(BigInteger)
    lat = Column(Float)
    lon = Column(Float)
    alt = Column(Integer)
    pol = Column(Integer)
    mds = Column(Integer)
    mcg = Column(Integer)
    status = Column(Integer)
    region = Column(Integer)
    delay = Column(Float)
    lonc = Column(Float)
    latc = Column(Float)

    # Beziehung: Ein Measurement hat viele Signals.
    # 'cascade' sorgt dafür, dass Signals mit dem Measurement gelöscht werden.
    signals = relationship("Signal", back_populates="measurement", cascade="all, delete-orphan")


# Definition der 'signals'-Tabelle als Python-Klasse
class Signal(Base):
    __tablename__ = 'signals'

    id = Column(Integer, primary_key=True)
    sta = Column(Integer)
    time = Column(BigInteger)
    lat = Column(Float)
    lon = Column(Float)
    alt = Column(Integer)
    status = Column(Integer)

    # Fremdschlüssel zur Verknüpfung mit der 'measurements'-Tabelle
    measurement_id = Column(Integer, ForeignKey('measurements.id', ondelete="CASCADE"))
    # Rückbeziehung zum Measurement-Objekt
    measurement = relationship("Measurement", back_populates="signals")


class DBHelper:
    def __init__(self, db_url):
        """
        Initialisiert den DBHelper mit einer Datenbank-URL.
        z.B.: "postgresql+psycopg2://user:password@host:port/dbname"
        """
        self.engine = create_engine(db_url)
        # Session-Factory, um mit der Datenbank zu kommunizieren
        self.Session = sessionmaker(bind=self.engine)

    def _to_dict(self, measurement):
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
        Base.metadata.create_all(self.engine)
        print("Datenbank initialisiert. Tabellen sind bereit.")

    def clear(self):
        """Leert alle Daten aus den Tabellen."""
        with self.Session() as session:
            # Effizienteres Löschen ohne Laden der Objekte
            session.query(Signal).delete()
            session.query(Measurement).delete()
            session.commit()
        print("Alle Tabellen wurden geleert.")

    def add_row(self, data):
        """Fügt einen neuen Datensatz als Objekt hinzu."""
        # Erstelle das Haupt-Measurement-Objekt
        new_measurement = Measurement(
            time=data["time"], lat=data["lat"], lon=data["lon"], alt=data["alt"],
            pol=data["pol"], mds=data["mds"], mcg=data["mcg"], status=data["status"],
            region=data["region"], delay=data["delay"], lonc=data["lonc"], latc=data["latc"]
        )

        # Erstelle die zugehörigen Signal-Objekte und füge sie hinzu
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
            # Die ID wird nach dem commit automatisch zugewiesen
            print(f"Datensatz mit ID {new_measurement.id} wurde hinzugefügt.")
            return new_measurement.id

    def remove_row(self, measurement_id):
        """Entfernt einen Datensatz anhand seiner ID."""
        with self.Session() as session:
            # Finde das Objekt anhand des Primärschlüssels
            measurement_to_delete = session.get(Measurement, measurement_id)
            if measurement_to_delete:
                session.delete(measurement_to_delete)
                session.commit()
                print(f"Datensatz mit ID {measurement_id} wurde entfernt.")
            else:
                print(f"Datensatz mit ID {measurement_id} nicht gefunden.")

    def get_row_by_id(self, measurement_id):
        """
        Holt einen einzelnen Datensatz anhand seiner ID, inklusive der zugehörigen Signale.
        Gibt ein Dictionary oder None zurück.
        """
        with self.Session() as session:
            # .options(joinedload(...)) sorgt für eine effiziente Abfrage mit JOIN.
            # .get() ist optimiert für die Suche nach Primärschlüsseln.
            measurement = session.query(Measurement).options(joinedload(Measurement.signals)).get(measurement_id)
            return self._to_dict(measurement)

    def get_all_rows(self):
        """
        Holt alle Datensätze, inklusive der zugehörigen Signale.
        Gibt eine Liste von Dictionaries zurück.
        """
        with self.Session() as session:
            measurements = session.query(Measurement).options(joinedload(Measurement.signals)).all()
            return [self._to_dict(m) for m in measurements]

    def get_row_count(self):
        """
        Gibt die Gesamtzahl der Einträge in der 'measurements'-Tabelle zurück.
        """
        with self.Session() as session:
            count = session.query(Measurement).count()
        return count

    def get_database_size(self, pretty=False):
        """
        Gibt die Größe der Datenbank zurück.

        :param pretty: Wenn True, wird ein formatierter String (z.B. "16 MB") zurückgegeben.
                       Wenn False, wird die Größe in Megabyte als Fließkommazahl zurückgegeben.
        :return: Die Datenbankgröße als String oder Float.
        """
        with self.Session() as session:
            db_name = self.engine.url.database

            if pretty:
                sql = text("SELECT pg_size_pretty(pg_database_size(:db_name))")
            else:
                # Berechnet die Größe in MB
                sql = text("SELECT pg_database_size(:db_name) / (1024 * 1024.0)")

            result = session.execute(sql, {"db_name": db_name})

            size = result.scalar_one()

        return size
    def check_schema_exists(self):
        inspector = inspect(self.engine)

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
