# BlitzScraper

LZW-komprimierte WebSocket-Daten von [Blitzortung.org](https://blitzortung.org/) scrapen und in InfluxDB speichern.

## Setup

### 1. `.env` konfigurieren

```env
# InfluxDB
INFLUX_URL="http://influxdb:8086"
INFLUX_TOKEN="your-secret-token-here"
INFLUX_ORG="blitzscraper"
INFLUX_BUCKET="blitz"
INFLUX_PORT=8086
INFLUX_USER="admin"
INFLUX_PASSWORD="change-me"

# WebSocket credentials (Blitzortung)
USR=""
PASSWD=""
```

### 2. Docker starten

```bash
docker compose up -d
```

InfluxDB ist dann unter `http://localhost:8086` erreichbar.

### 3. Logs prüfen

```bash
docker compose logs -f app
```

## WebSocket Quellen

Blitzortung bietet mehrere Endpoints mit identischen Daten:

```
wss://ws1.blitzortung.org/
wss://ws2.blitzortung.org/
wss://ws7.blitzortung.org/
wss://ws8.blitzortung.org/
```

Der aktive Endpoint ist in `src/services/websocket_service.py` konfiguriert.

## Datenstruktur

### Measurement (`blitz`)

| Tag/Field | Typ | Beschreibung |
|-----------|-----|--------------|
| lat, lon | Tag | Geo-Koordinaten (indexiert) |
| alt | Field | Höhe |
| pol | Field | Polarität |
| mds | Field | Max Distance to Station |
| mcg | Field | Multiplicity CG |
| status | Field | Status-Flag |
| region | Field | Regions-ID |
| delay | Field | Latenz in ms |
| lonc, latc | Field | Zentrumskoordinaten |
| signal_count | Field | Anzahl Signale |

### Signal (`signal`)

| Tag/Field | Typ | Beschreibung |
|-----------|-----|--------------|
| lat, lon | Tag | Geo-Koordinaten der Station |
| sta | Field | Stations-ID |
| alt | Field | Höhe |
| status | Field | Status-Flag |
| sig_time | Field | Signal-Timestamp |

## Disk Usage

```
~24 MB / hour (PostgreSQL, unkomprimiert)
~1-2 MB / hour (InfluxDB, komprimiert)
~7188 Einträge / hour
```

## Testing

```bash
uv run python src/testing.py
```
