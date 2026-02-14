from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time
from math import cos, radians, sin
from tkinter import BOTH, LEFT, RIGHT, TOP, VERTICAL, Canvas, StringVar, Tk
from tkinter import messagebox, ttk
from zoneinfo import ZoneInfo

try:
    import swisseph as swe
except Exception:
    swe = None

try:
    from lunardate import LunarDate
except Exception:
    LunarDate = None

THAI_SOLAR_MONTHS = [
    "มกราคม",
    "กุมภาพันธ์",
    "มีนาคม",
    "เมษายน",
    "พฤษภาคม",
    "มิถุนายน",
    "กรกฎาคม",
    "สิงหาคม",
    "กันยายน",
    "ตุลาคม",
    "พฤศจิกายน",
    "ธันวาคม",
]

THAI_ZODIAC_SIGNS = [
    "เมษ",
    "พฤษภ",
    "เมถุน",
    "กรกฎ",
    "สิงห์",
    "กันย์",
    "ตุล",
    "พิจิก",
    "ธนู",
    "มังกร",
    "กุมภ์",
    "มีน",
]

PLANETS = [
    ("อาทิตย์", "SUN", "#FBC02D"),
    ("จันทร์", "MOON", "#CFD8DC"),
    ("พุธ", "MERCURY", "#66BB6A"),
    ("ศุกร์", "VENUS", "#EC407A"),
    ("อังคาร", "MARS", "#EF5350"),
    ("พฤหัส", "JUPITER", "#FFA726"),
    ("เสาร์", "SATURN", "#8D6E63"),
    ("มฤตยู", "URANUS", "#26C6DA"),
    ("เนปจูน", "NEPTUNE", "#5C6BC0"),
    ("พลูโต", "PLUTO", "#AB47BC"),
]


@dataclass(frozen=True)
class PlanetPosition:
    name: str
    longitude: float
    sign: str
    degree_in_sign: float


@dataclass(frozen=True)
class HousePosition:
    house: int
    longitude: float
    sign: str
    degree_in_sign: float


def to_buddhist_year(dt: date) -> int:
    return dt.year + 543


def solar_calendar_text(dt: date) -> str:
    return f"{dt.day} {THAI_SOLAR_MONTHS[dt.month - 1]} พ.ศ. {to_buddhist_year(dt)}"


def lunar_calendar_text(dt: date) -> str:
    if LunarDate is None:
        return "ยังไม่พบไลบรารี lunardate (pip install lunardate)"
    lunar = LunarDate.fromSolarDate(dt.year, dt.month, dt.day)
    leap = " (อธิกเดือน)" if lunar.isLeapMonth else ""
    return f"ปีจันทรคติ {lunar.year}, เดือน {lunar.month}{leap}, วัน {lunar.day}"


def zodiac_sign_from_longitude(longitude: float) -> tuple[str, float]:
    normalized = longitude % 360.0
    sign_index = int(normalized // 30)
    degree_in_sign = normalized % 30
    return THAI_ZODIAC_SIGNS[sign_index], degree_in_sign


def julian_day_utc(dt_utc: datetime) -> float:
    return swe.julday(
        dt_utc.year,
        dt_utc.month,
        dt_utc.day,
        dt_utc.hour + dt_utc.minute / 60 + dt_utc.second / 3600,
    )


def calculate_planets_utc(dt_utc: datetime) -> list[PlanetPosition]:
    if swe is None:
        return []
    jd = julian_day_utc(dt_utc)
    out: list[PlanetPosition] = []
    for planet_name, swe_name, _ in PLANETS:
        body = getattr(swe, swe_name)
        result = swe.calc_ut(jd, body)
        longitude = float(result[0][0])
        sign, degree = zodiac_sign_from_longitude(longitude)
        out.append(
            PlanetPosition(
                name=planet_name,
                longitude=longitude,
                sign=sign,
                degree_in_sign=degree,
            )
        )
    return out


def calculate_houses_utc(dt_utc: datetime, latitude: float, longitude: float) -> tuple[list[HousePosition], float]:
    if swe is None:
        return [], 0.0
    jd = julian_day_utc(dt_utc)
    cusps, ascmc = swe.houses_ex(jd, latitude, longitude, b"P")

    houses: list[HousePosition] = []
    for i, cusp in enumerate(cusps, start=1):
        sign, degree = zodiac_sign_from_longitude(float(cusp))
        houses.append(
            HousePosition(
                house=i,
                longitude=float(cusp),
                sign=sign,
                degree_in_sign=degree,
            )
        )
    return houses, float(ascmc[0])


def circular_midpoint(a: float, b: float) -> float:
    delta = (b - a) % 360.0
    return (a + delta / 2.0) % 360.0


def theta_to_canvas(cx: float, cy: float, radius: float, theta_deg: float) -> tuple[float, float]:
    # 0 deg at top, clockwise positive.
    rad = radians(theta_deg)
    return cx + radius * sin(rad), cy - radius * cos(rad)


class AstrologyDesktopApp:
    def __init__(self, root: Tk) -> None:
        self.root = root
        self.root.title("โหราศาสตร์ไทย - จักรราศี")
        self.root.geometry("1300x860")

        self.date_var = StringVar(value="1990-01-01")
        self.time_var = StringVar(value="12:00")
        self.tz_var = StringVar(value="Asia/Bangkok")
        self.lat_var = StringVar(value="13.7563")
        self.lon_var = StringVar(value="100.5018")
        self.utc_var = StringVar(value="เวลา UTC: -")
        self.solar_var = StringVar(value="สุริยคติ: -")
        self.lunar_var = StringVar(value="จันทรคติ: -")
        self.asc_var = StringVar(value="ลัคนา (ASC): -")

        self.planets: list[PlanetPosition] = []
        self.houses: list[HousePosition] = []
        self.ascendant: float = 0.0

        self._build_ui()
        self.calculate_and_render()

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=BOTH, expand=True)

        left = ttk.Frame(main)
        left.pack(side=LEFT, fill="y", padx=(0, 10))
        right = ttk.Frame(main)
        right.pack(side=RIGHT, fill=BOTH, expand=True)

        ttk.Label(left, text="ข้อมูลวันเวลาเกิด", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))

        self._labeled_entry(left, "วันที่ (YYYY-MM-DD)", self.date_var)
        self._labeled_entry(left, "เวลา (HH:MM)", self.time_var)

        ttk.Label(left, text="เขตเวลา").pack(anchor="w")
        tz_box = ttk.Combobox(
            left,
            textvariable=self.tz_var,
            values=["Asia/Bangkok", "UTC", "Asia/Tokyo", "Europe/London", "America/New_York"],
            state="readonly",
            width=28,
        )
        tz_box.pack(anchor="w", pady=(0, 8))

        self._labeled_entry(left, "ละติจูด (Latitude)", self.lat_var)
        self._labeled_entry(left, "ลองจิจูด (Longitude)", self.lon_var)

        ttk.Button(left, text="คำนวณใหม่", command=self.calculate_and_render).pack(anchor="w", pady=(8, 10))

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)
        ttk.Label(left, textvariable=self.utc_var, wraplength=320).pack(anchor="w", pady=2)
        ttk.Label(left, textvariable=self.solar_var, wraplength=320).pack(anchor="w", pady=2)
        ttk.Label(left, textvariable=self.lunar_var, wraplength=320).pack(anchor="w", pady=2)
        ttk.Label(left, textvariable=self.asc_var, wraplength=320, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(6, 2))

        if swe is None:
            ttk.Label(
                left,
                text="ยังไม่พบไลบรารี pyswisseph (pip install pyswisseph)",
                foreground="#B71C1C",
                wraplength=320,
            ).pack(anchor="w", pady=(8, 2))

        chart_frame = ttk.Frame(right)
        chart_frame.pack(side=TOP, fill="both", expand=True)

        self.canvas = Canvas(chart_frame, bg="#FAFAFA", height=620, highlightthickness=1, highlightbackground="#E0E0E0")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _: self.draw_chart())

        tables = ttk.Frame(right)
        tables.pack(fill="both", expand=True, pady=(10, 0))

        planet_frame = ttk.LabelFrame(tables, text="ตารางตำแหน่งดาว")
        planet_frame.pack(side=LEFT, fill="both", expand=True, padx=(0, 6))
        house_frame = ttk.LabelFrame(tables, text="ตารางเรือนชะตา")
        house_frame.pack(side=RIGHT, fill="both", expand=True, padx=(6, 0))

        self.planet_tree = self._create_tree(
            planet_frame,
            columns=("ดาว", "ลองจิจูด", "ราศี", "องศาในราศี"),
            widths=(120, 120, 80, 120),
        )
        self.house_tree = self._create_tree(
            house_frame,
            columns=("เรือน", "ลองจิจูด", "ราศี", "องศาในราศี"),
            widths=(70, 120, 80, 120),
        )

    def _labeled_entry(self, parent: ttk.Frame, label: str, var: StringVar) -> None:
        ttk.Label(parent, text=label).pack(anchor="w")
        ttk.Entry(parent, textvariable=var, width=32).pack(anchor="w", pady=(0, 8))

    def _create_tree(self, parent: ttk.Frame, columns: tuple[str, ...], widths: tuple[int, ...]) -> ttk.Treeview:
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=10)
        for col, width in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=width, anchor="center")
        scroll = ttk.Scrollbar(parent, orient=VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side=LEFT, fill=BOTH, expand=True, padx=(4, 0), pady=4)
        scroll.pack(side=RIGHT, fill="y", pady=4, padx=(0, 4))
        return tree

    def parse_inputs(self) -> tuple[datetime, date, float, float]:
        try:
            d = datetime.strptime(self.date_var.get().strip(), "%Y-%m-%d").date()
        except ValueError as exc:
            raise ValueError("รูปแบบวันที่ไม่ถูกต้อง ต้องเป็น YYYY-MM-DD") from exc

        try:
            t = datetime.strptime(self.time_var.get().strip(), "%H:%M").time()
        except ValueError as exc:
            raise ValueError("รูปแบบเวลาไม่ถูกต้อง ต้องเป็น HH:MM") from exc

        tz_name = self.tz_var.get().strip()
        try:
            tz = ZoneInfo(tz_name)
        except Exception as exc:
            raise ValueError(f"เขตเวลาไม่ถูกต้อง: {tz_name}") from exc

        try:
            lat = float(self.lat_var.get().strip())
            lon = float(self.lon_var.get().strip())
        except ValueError as exc:
            raise ValueError("ละติจูด/ลองจิจูดต้องเป็นตัวเลข") from exc

        if not (-90.0 <= lat <= 90.0):
            raise ValueError("ละติจูดต้องอยู่ในช่วง -90 ถึง 90")
        if not (-180.0 <= lon <= 180.0):
            raise ValueError("ลองจิจูดต้องอยู่ในช่วง -180 ถึง 180")

        dt_local = datetime.combine(d, t).replace(tzinfo=tz)
        return dt_local.astimezone(ZoneInfo("UTC")), d, lat, lon

    def calculate_and_render(self) -> None:
        try:
            dt_utc, input_date, lat, lon = self.parse_inputs()
            self.planets = calculate_planets_utc(dt_utc)
            self.houses, self.ascendant = calculate_houses_utc(dt_utc, lat, lon)

            self.utc_var.set(f"เวลา UTC: {dt_utc.strftime('%Y-%m-%d %H:%M:%S')}")
            self.solar_var.set(f"สุริยคติ: {solar_calendar_text(input_date)}")
            self.lunar_var.set(f"จันทรคติ: {lunar_calendar_text(input_date)}")

            if self.houses:
                asc_sign, asc_degree = zodiac_sign_from_longitude(self.ascendant)
                self.asc_var.set(f"ลัคนา (ASC): {self.ascendant:.4f}° | {asc_sign} {asc_degree:.4f}°")
            else:
                self.asc_var.set("ลัคนา (ASC): -")

            self.populate_tables()
            self.draw_chart()
        except Exception as err:
            messagebox.showerror("ข้อมูลไม่ถูกต้อง", str(err))

    def populate_tables(self) -> None:
        for row in self.planet_tree.get_children():
            self.planet_tree.delete(row)
        for row in self.house_tree.get_children():
            self.house_tree.delete(row)

        for p in self.planets:
            self.planet_tree.insert(
                "",
                "end",
                values=(
                    p.name,
                    f"{p.longitude:.4f}",
                    p.sign,
                    f"{p.degree_in_sign:.4f}",
                ),
            )

        for h in self.houses:
            self.house_tree.insert(
                "",
                "end",
                values=(
                    h.house,
                    f"{h.longitude:.4f}",
                    h.sign,
                    f"{h.degree_in_sign:.4f}",
                ),
            )

    def draw_chart(self) -> None:
        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 620)
        height = max(self.canvas.winfo_height(), 620)
        cx, cy = width / 2, height / 2
        r_outer = min(width, height) * 0.43
        r_inner = r_outer * 0.65

        self.canvas.create_oval(cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer, outline="#37474F", width=2)
        self.canvas.create_oval(cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner, outline="#78909C", width=1)

        for i, sign in enumerate(THAI_ZODIAC_SIGNS):
            theta = i * 30.0
            x1, y1 = theta_to_canvas(cx, cy, r_inner, theta)
            x2, y2 = theta_to_canvas(cx, cy, r_outer, theta)
            self.canvas.create_line(x1, y1, x2, y2, fill="#90A4AE", width=1)

            lx, ly = theta_to_canvas(cx, cy, r_outer + 20, theta + 15)
            self.canvas.create_text(lx, ly, text=sign, fill="#263238", font=("Segoe UI", 10, "bold"))

        for i in range(12):
            theta = i * 30.0
            tx, ty = theta_to_canvas(cx, cy, r_outer + 38, theta)
            self.canvas.create_text(tx, ty, text=str(int(theta)), fill="#607D8B", font=("Segoe UI", 8))

        for house in self.houses:
            x1, y1 = theta_to_canvas(cx, cy, r_inner * 0.35, house.longitude)
            x2, y2 = theta_to_canvas(cx, cy, r_outer, house.longitude)
            self.canvas.create_line(x1, y1, x2, y2, fill="#455A64", width=1, dash=(4, 2))

        for i, house in enumerate(self.houses):
            next_house = self.houses[(i + 1) % len(self.houses)]
            mid = circular_midpoint(house.longitude, next_house.longitude)
            hx, hy = theta_to_canvas(cx, cy, r_inner * 0.55, mid)
            self.canvas.create_text(hx, hy, text=f"H{house.house}", fill="#0D47A1", font=("Segoe UI", 9, "bold"))

        for idx, planet in enumerate(self.planets):
            color = PLANETS[idx][2]
            pr = r_inner * (0.72 + (idx % 3) * 0.08)
            px, py = theta_to_canvas(cx, cy, pr, planet.longitude)
            self.canvas.create_oval(px - 6, py - 6, px + 6, py + 6, fill=color, outline="#263238")
            self.canvas.create_text(px, py - 12, text=planet.name, fill="#1B1B1B", font=("Segoe UI", 8, "bold"))

        if self.houses:
            ax, ay = theta_to_canvas(cx, cy, r_outer + 2, self.ascendant)
            self.canvas.create_polygon(
                [ax, ay - 10, ax + 9, ay, ax, ay + 10, ax - 9, ay],
                fill="#1E88E5",
                outline="#0D47A1",
            )
            self.canvas.create_text(ax, ay - 18, text="ASC", fill="#0D47A1", font=("Segoe UI", 9, "bold"))


def main() -> None:
    root = Tk()
    style = ttk.Style()
    if "vista" in style.theme_names():
        style.theme_use("vista")
    AstrologyDesktopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
