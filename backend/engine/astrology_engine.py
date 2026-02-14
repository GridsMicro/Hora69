import swisseph as swe
from datetime import datetime
import math

class AstrologyEngine:
    def __init__(self):
        # Set ephemeris path (default or system path)
        # In Docker, we will ensure the files are available
        pass

    def get_planet_positions(self, date_time: datetime, lat: float, lon: float):
        """
        Calculate planet positions using Sidereal Zodiac (Lahiri Ayanamsa)
        """
        # Set julian day
        jd = swe.julday(date_time.year, date_time.month, date_time.day, 
                        date_time.hour + date_time.minute/60.0 + date_time.second/3600.0)
        
        # Set Sidereal Mode to Lahiri (Standard for Thai Astrology)
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        
        planets = {
            "Sun": swe.SUN,
            "Moon": swe.MOON,
            "Mercury": swe.MERCURY,
            "Venus": swe.VENUS,
            "Mars": swe.MARS,
            "Jupiter": swe.JUPITER,
            "Saturn": swe.SATURN,
            "Rahu": swe.MEAN_NODE, # ราหู
        }
        
        results = {}
        for name, id in planets.items():
            # Calculate position in sidereal zodiac
            pos, _ = swe.calc_ut(jd, id, swe.FLG_SIDEREAL)
            results[name] = {
                "longitude": pos[0],
                "latitude": pos[1],
                "distance": pos[2],
                "speed": pos[3],
                "zodiac_sign": int(pos[0] / 30) + 1, # 1-12
                "degree_in_sign": pos[0] % 30
            }
            
        # Add Ketu (เกตุ) - Opposite of Rahu
        rahu_lon = results["Rahu"]["longitude"]
        ketu_lon = (rahu_lon + 180) % 360
        results["Ketu"] = {
            "longitude": ketu_lon,
            "zodiac_sign": int(ketu_lon / 30) + 1,
            "degree_in_sign": ketu_lon % 30
        }
        
        return results

    def get_houses(self, date_time: datetime, lat: float, lon: float):
        """
        Calculate Ascendant (ลัคนา) and 12 Houses (ภพ)
        Using Placidus or Porphyry as common for Thai context (often customized)
        Defaulting to 'P' (Porphyry) which is simple and common in some Thai lineages
        """
        jd = swe.julday(date_time.year, date_time.month, date_time.day, 
                        date_time.hour + date_time.minute/60.0 + date_time.second/3600.0)
        
        # Set Sidereal Mode
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        
        # Calculate houses
        # 'P' for Porphyry, 'W' for Whole Sign (Thai astrology often uses Whole Sign or specific tables)
        # Let's use Whole Sign ('W') as it's very common in Thai traditional systems
        cusps, ascmc = swe.houses_ex(jd, lat, lon, b'W', swe.FLG_SIDEREAL)
        
        houses = []
        house_names = ["ตนุ", "กดุมพะ", "สหัชชะ", "พันธุ", "ปุตตะ", "อริ", 
                       "ปัตนิ", "มรณะ", "ศุภะ", "กัมมะ", "ลาภะ", "วินาศน์"]
        
        for i in range(12):
            houses.append({
                "house_number": i + 1,
                "thai_name": house_names[i],
                "longitude": cusps[i],
                "zodiac_sign": int(cusps[i] / 30) + 1,
                "degree_in_sign": cusps[i] % 30
            })
            
        return {
            "ascendant": ascmc[0],
            "mc": ascmc[1],
            "houses": houses
        }
