from dotenv import load_dotenv

from src.repositories import MeasurementRepository
from src.services import start_websocket


def main():
    print("Loading environment variables...")
    load_dotenv()

    db = MeasurementRepository()
    if not db.check_schema_exists():
        print("Reinitializing...")
        db.initialize()

    start_websocket()


if __name__ == '__main__':
    main()
