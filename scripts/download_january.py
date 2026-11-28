
from pathlib import Path
import requests

URL = (
    "https://d37ci6vzurychx.cloudfront.net/"
    "trip-data/yellow_tripdata_2024-01.parquet"
)

DESTINATION = Path(
    "data/raw/yellow_taxi/yellow_tripdata_2024-01.parquet"
)


def download():
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)

    if DESTINATION.exists():
        print("File already exists:", DESTINATION)
        print("Size:", DESTINATION.stat().st_size, "bytes")
        return

    print("Downloading January 2024 dataset...")

    with requests.get(URL, stream=True, timeout=(15, 180)) as response:
        response.raise_for_status()

        with open(DESTINATION, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    file.write(chunk)

    print("Download completed!")
    print("File:", DESTINATION)
    print("Size:", round(DESTINATION.stat().st_size / (1024 * 1024), 2), "MB")


if __name__ == "__main__":
    download()
