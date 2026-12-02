from dotenv import load_dotenv

from src.repositories.blitz_repository import BlitzRepository

load_dotenv()


def main() -> None:
    repo = BlitzRepository()

    print("--- InfluxDB Connection ---")
    if repo.check_connection():
        print("Connected ✓")
    else:
        print("Connection failed ✗")
        return

    print("\n--- Measurement Count ---")
    count = repo.get_measurement_count()
    print(f"Total measurements: {count}")

    print("\n--- Recent Measurements (last 1h) ---")
    recent = repo.get_recent_measurements(hours=1, limit=5)
    for m in recent:
        print(m)

    print("\n--- Database Size (30d estimate) ---")
    size_mb = repo.get_database_size_mb()
    print(f"Estimated size: {size_mb} MB")


if __name__ == "__main__":
    main()
