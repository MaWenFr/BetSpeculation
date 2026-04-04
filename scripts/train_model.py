import asyncio

from app.config import get_settings
from app.data_sources import fetch_historical_csv
from app.model import ModelService


async def main() -> None:
    settings = get_settings()
    model_service = ModelService(settings.model_file)
    df = await fetch_historical_csv(settings.historical_csv_url)
    metrics = model_service.train(df)
    print("Training complete")
    print(metrics)


if __name__ == "__main__":
    asyncio.run(main())
