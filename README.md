[![SWUbanner](https://raw.githubusercontent.com/vshymanskyy/StandWithUkraine/main/banner-direct-single.svg)](https://stand-with-ukraine.pp.ua/)

<br>
# UkrHMC Radiation & Weather Data Client

Асинхронна бібліотека на Python (`aiohttp` / `asyncio`) для отримання, парсингу та логування даних радіаційного фону, гідрології та погоди з публічних ендпоінтів Українського гідрометеорологічного центру (Укргідрометцентр).

## 📋 Про проект

Клієнт дає змогу в асинхронному режимі запитувати каталог станцій моніторингу та отримувати поточні дані вимірювань (у тому числі радіаційні спостереження та рівні води) у вигляді зручних об'єктів/моделей даних.

## ✨ Основні можливості

* **Радіаційний моніторинг:** Отримання каталогу радіаційних станцій та актуальних показників випромінювання (`async_get_radiation_data`).
* **Повністю асинхронний:** Побудований на `aiohttp` з обробкою таймаутів та помилок (`UkrHMCConnectionError`, `UkrHMCDataError`).

## 🚀 Використання

```python
import asyncio
from aiohttp import ClientSession
from ukrhmc import UkrHMCClient

async def main():
    async with ClientSession() as session:
        client = UkrHMCClient(session)
        
        # Отримання даних радіаційного фону
        stations, observations = await client.async_get_radiation_data()
        print(f"Завантажено станцій: {len(stations)}")

asyncio.run(main())
