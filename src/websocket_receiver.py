from dotenv import load_dotenv

from src.repositories.blitz_repository import BlitzRepository
from src.services.websocket_service import start_websocket


def main() -> None:
    print("Loading environment variables...")
    load_dotenv()

    repo = BlitzRepository()
    if repo.check_connection():
        print("Connected to InfluxDB ✓")
    else:
        print("ERROR: Cannot connect to InfluxDB ✗")
        raise SystemExit(1)

    start_websocket()


if __name__ == '__main__':
    main()
