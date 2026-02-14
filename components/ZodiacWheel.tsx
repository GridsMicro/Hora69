"use client";

import { motion } from "framer-motion";

interface Planet {
    longitude: number;
    zodiac_sign: number;
    degree_in_sign: number;
}

interface ZodiacWheelProps {
    planets?: Record<string, Planet>;
    ascendant?: number;
}

const ZODIAC_SIGNS = [
    "เมษ", "พฤษภ", "เมถุน", "กรกฎ", "สิงห์", "กันย์",
    "ตุลย์", "พิจิก", "ธนู", "มังกร", "กุมภ์", "มีน"
];

const PLANET_NUMBERS: Record<string, string> = {
    "Sun": "๑", "Moon": "๒", "Mars": "๓", "Mercury": "๔",
    "Jupiter": "๕", "Venus": "๖", "Saturn": "๗", "Rahu": "๘", "Ketu": "๙"
};

export default function ZodiacWheel({ planets = {}, ascendant = 0 }: ZodiacWheelProps) {
    const size = 400; // Smaller size for "Compact" feel
    const center = size / 2;
    const padding = 20;
    const gridSide = size - padding * 2;
    const cell = gridSide / 3;

    const x0 = padding;
    const x1 = padding + cell;
    const x2 = padding + cell * 2;
    const x3 = padding + cell * 3;

    const y0 = padding;
    const y1 = padding + cell;
    const y2 = padding + cell * 2;
    const y3 = padding + cell * 3;

    // Function to get the center coordinate of a zodiac sign (0-11)
    // 0=Aries (Top), 1=Taurus (Top-Left), etc.
    const getSignPos = (signInput: number) => {
        // In Thai Duang, signs are often fixed to houses:
        // 0: Aries (Top Mid)
        // 1: Taurus (T-L)
        // 2: Gemini (L-Mid)
        // 3: Cancer (B-L)
        // 4: Leo (B-Mid)
        // 5: Virgo (B-R)
        // 6: Libra (R-Mid)
        // 7: Scorpio (T-R)
        // Wait, this is only 8.
        // Let's use the 1+2 split:
        const sign = signInput % 12;
        const offset = 22; // Tiny offset for planet stacking

        const posMap: Record<number, { x: number, y: number }> = {
            0: { x: center, y: y0 + cell / 2 },       // Aries: Top
            1: { x: x1 - cell / 4, y: y1 - cell / 4 }, // Taurus: TL-1
            2: { x: x1 - cell / 2, y: y1 - cell / 2 }, // Gemini: TL-2 ... wait
        };

        // Better: use relative center calculation
        // Cardinal points:
        if (sign === 0) return { x: center, y: y0 + cell / 2 }; // Top
        if (sign === 3) return { x: x0 + cell / 2, y: center }; // Left
        if (sign === 6) return { x: center, y: y3 - cell / 2 }; // Bottom
        if (sign === 9) return { x: x3 - cell / 2, y: center }; // Right

        // Near Corners (split into 2 each)
        if (sign === 1) return { x: x1 - cell / 3, y: y1 - cell / 1.5 }; // TL upper
        if (sign === 2) return { x: x1 - cell / 1.5, y: y1 - cell / 3 }; // TL lower

        if (sign === 4) return { x: x1 - cell / 1.5, y: y2 + cell / 3 }; // BL upper
        if (sign === 5) return { x: x1 - cell / 3, y: y2 + cell / 1.5 }; // BL lower

        if (sign === 7) return { x: x2 + cell / 3, y: y2 + cell / 1.5 }; // BR lower
        if (sign === 8) return { x: x2 + cell / 1.5, y: y2 + cell / 3 }; // BR upper

        if (sign === 10) return { x: x2 + cell / 1.5, y: y1 - cell / 3 }; // TR lower
        if (sign === 11) return { x: x2 + cell / 3, y: y1 - cell / 1.5 }; // TR upper

        return { x: center, y: center };
    };

    return (
        <div className="relative w-full max-w-[280px] aspect-square mx-auto">
            <svg viewBox={`0 0 ${size} ${size}`} className="w-full h-full drop-shadow-[0_0_30px_rgba(212,175,55,0.2)]">
                {/* Double Circle Frame */}
                <circle cx={center} cy={center} r={size / 2 - 5} fill="none" stroke="gold" strokeWidth="0.5" opacity="0.3" />
                <circle cx={center} cy={center} r={size / 2 - 12} fill="none" stroke="gold" strokeWidth="1.5" opacity="0.5" />

                {/* The 3x3 Chakra Grid */}
                <g stroke="gold" strokeWidth="1.5" strokeOpacity="0.8">
                    <line x1={x1} y1={y0} x2={x1} y2={y3} />
                    <line x1={x2} y1={y0} x2={x2} y2={y3} />
                    <line x1={x0} y1={y1} x2={x3} y2={y1} />
                    <line x1={x0} y1={y2} x2={x3} y2={y2} />
                    {/* Diagonals */}
                    <line x1={x0} y1={y0} x2={x1} y2={y1} />
                    <line x1={x3} y1={y0} x2={x2} y2={y1} />
                    <line x1={x0} y1={y3} x2={x1} y2={y2} />
                    <line x1={x3} y1={y3} x2={x2} y2={y2} />
                </g>

                {/* Central Lagn (Ascendant) */}
                <motion.g
                    initial={{ opacity: 0, scale: 0.8 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="cursor-help"
                >
                    <text
                        x={center} y={center}
                        fill="red" fontSize="40"
                        textAnchor="middle" dominantBaseline="middle"
                        className="font-bold drop-shadow-[0_0_8px_rgba(255,0,0,0.5)]"
                    >
                        ล
                    </text>
                </motion.g>

                {/* Planets Display */}
                {Object.entries(planets).map(([name, data], i) => {
                    const { x, y } = getSignPos(data.zodiac_sign - 1); // 1-indexed to 0-indexed
                    return (
                        <motion.g
                            key={name}
                            initial={{ scale: 0 }}
                            animate={{ scale: 1 }}
                            transition={{ type: "spring", stiffness: 200, delay: i * 0.05 }}
                        >
                            <text
                                x={x + (i % 2 === 0 ? -12 : 12)}
                                y={y + (i > 4 ? 12 : -12)}
                                fill="gold" fontSize="16"
                                textAnchor="middle" dominantBaseline="middle"
                                className="font-bold drop-shadow-md"
                            >
                                {PLANET_NUMBERS[name] || "•"}
                            </text>
                        </motion.g>
                    );
                })}
            </svg>
        </div>
    );
}
