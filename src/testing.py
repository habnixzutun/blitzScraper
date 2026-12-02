from dotenv import load_dotenv

from src.repositories import MeasurementRepository

load_dotenv()


def main():
    db = MeasurementRepository()

    print("\n--- Hole Eintrag 234 ---")
    result = db.get_row_by_id(234)
    print(result)


if __name__ == "__main__":
    main()
