from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from pydantic import BaseModel
from engine.astrology_engine import AstrologyEngine

app = FastAPI(title="HoRa69 Astrology API")

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = AstrologyEngine()

class ChartRequest(BaseModel):
    birth_date: str  # YYYY-MM-DD
    birth_time: str  # HH:MM
    latitude: float
    longitude: float

@app.get("/")
async def root():
    return {"message": "Welcome to HoRa69 Astrology API"}

@app.post("/calculate_chart")
async def calculate_chart(request: ChartRequest):
    try:
        # Robust time parsing
        try:
            dt = datetime.strptime(f"{request.birth_date} {request.birth_time}", "%Y-%m-%d %H:%M")
        except ValueError:
            dt = datetime.strptime(f"{request.birth_date} {request.birth_time}", "%Y-%m-%d %H:%M:%S")
        
        planets = engine.get_planet_positions(dt, request.latitude, request.longitude)
        houses = engine.get_houses(dt, request.latitude, request.longitude)
        
        return {
            "datetime": dt_str,
            "coordinates": {"lat": request.latitude, "lon": request.longitude},
            "planets": planets,
            "houses": houses,
            "ascendant": houses["ascendant"]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/predictions/{planet}/{sign}")
async def get_prediction(planet: str, sign: int):
    # TODO: Fetch from actual database
    # Mock prediction for now
    predictions = {
        "Sun": {
            1: "มีความเชื่อมั่นในตนเองสูง มีความเป็นผู้นำ",
            2: "สนใจเรื่องทรัพย์สินเงินทอง มีความมั่นคงสูง",
            # ... add more
        }
    }
    desc = predictions.get(planet, {}).get(sign, "เป็นจังหวะชีวิตที่น่าสนใจ โปรดติดตามรายละเอียดเพิ่มเติม")
    return {"prediction": desc}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
