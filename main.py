from fastapi import FastAPI
from pydantic import BaseModel
import swisseph as swe
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

app = FastAPI()

SIGNS = [
    "Koç", "Boğa", "İkizler", "Yengeç", "Aslan", "Başak",
    "Terazi", "Akrep", "Yay", "Oğlak", "Kova", "Balık"
]

class NatalChartRequest(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    minute: int
    lat: float
    lon: float

def get_sign(deg: float):
    deg = deg % 360
    return {
        "sign": SIGNS[int(deg // 30)],
        "degree": round(deg % 30, 2),
        "longitude": round(deg, 4)
    }

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/natal-chart")
def natal_chart(data: NatalChartRequest):
    # Doğum anını Türkiye yerel saatinden UTC'ye çevir
    local_dt = datetime(
        data.year,
        data.month,
        data.day,
        data.hour,
        data.minute,
        tzinfo=ZoneInfo("Europe/Istanbul")
    )

    utc_dt = local_dt.astimezone(timezone.utc)
    utc_hour = utc_dt.hour + (utc_dt.minute / 60) + (utc_dt.second / 3600)

    jd = swe.julday(
        utc_dt.year,
        utc_dt.month,
        utc_dt.day,
        utc_hour
    )

    sun = swe.calc_ut(jd, swe.SUN)[0][0]
    moon = swe.calc_ut(jd, swe.MOON)[0][0]
    mercury = swe.calc_ut(jd, swe.MERCURY)[0][0]
    venus = swe.calc_ut(jd, swe.VENUS)[0][0]
    mars = swe.calc_ut(jd, swe.MARS)[0][0]
    jupiter = swe.calc_ut(jd, swe.JUPITER)[0][0]
    saturn = swe.calc_ut(jd, swe.SATURN)[0][0]

    houses, ascmc = swe.houses(jd, data.lat, data.lon)

    return {
        "sun": get_sign(sun),
        "moon": get_sign(moon),
        "mercury": get_sign(mercury),
        "venus": get_sign(venus),
        "mars": get_sign(mars),
        "jupiter": get_sign(jupiter),
        "saturn": get_sign(saturn),
        "ascendant": get_sign(ascmc[0]),
        "midheaven": get_sign(ascmc[1]),
        "houses": [
            {
                "house": i + 1,
                **get_sign(house_deg)
            }
            for i, house_deg in enumerate(houses)
        ]
    }