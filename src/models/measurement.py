from sqlalchemy import BigInteger, Column, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship

from src.database.engine import Base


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

    signals = relationship("Signal", back_populates="measurement", cascade="all, delete-orphan")


class Signal(Base):
    __tablename__ = 'signals'

    id = Column(Integer, primary_key=True)
    sta = Column(Integer)
    time = Column(BigInteger)
    lat = Column(Float)
    lon = Column(Float)
    alt = Column(Integer)
    status = Column(Integer)

    measurement_id = Column(Integer, ForeignKey('measurements.id', ondelete="CASCADE"))
    measurement = relationship("Measurement", back_populates="signals")
