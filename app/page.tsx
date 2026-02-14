"use client";

import { motion } from "framer-motion";
import { useState } from "react";
import { Sparkles, Calendar, Clock, MapPin } from "lucide-react";
import ZodiacWheel from "@/components/ZodiacWheel";

export default function Home() {
    const [loading, setLoading] = useState(false);
    const [chartData, setChartData] = useState<any>(null);
    const [formData, setFormData] = useState({
        birth_date: "",
        birth_time: "",
        latitude: 13.75,
        longitude: 100.50
    });

    const handleCalculate = async () => {
        if (!formData.birth_date || !formData.birth_time) return;
        setLoading(true);
        try {
            const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/calculate_chart`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            });

            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || "Calculation failed");
            }

            const data = await response.json();
            setChartData(data);
        } catch (error) {
            console.error("Calculation failed", error);
            alert("ไม่สามารถคำนวณได้: โปรดตรวจสอบข้อมูลวันเวลาเกิด");
        } finally {
            setLoading(false);
        }
    };

    return (
        <main className="min-h-screen relative overflow-hidden flex flex-col items-center justify-center p-4">
            {/* Background Elements */}
            <div className="absolute top-0 left-0 w-full h-full -z-10 bg-[radial-gradient(circle_at_20%_20%,_#1a1a2e_0%,_#0a0a0c_100%)]" />
            <div className="absolute -top-20 -left-20 w-48 h-48 bg-purple-600/5 rounded-full blur-[60px] animate-pulse" />
            <div className="absolute -bottom-20 -right-20 w-48 h-48 bg-gold/5 rounded-full blur-[60px] animate-pulse" />

            <div className="max-w-3xl w-full z-10 grid grid-cols-1 lg:grid-cols-2 gap-4 items-center">
                {/* Left Side: Text and Form */}
                <div className="space-y-4">
                    <section className="space-y-2">
                        <motion.div
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            className="inline-flex items-center space-x-2 px-2.5 py-0.5 rounded-full glass border border-white/10 text-gold text-[9px]"
                        >
                            <Sparkles size={10} />
                            <span className="font-outfit uppercase tracking-wider">รหัสลับแห่งดวงดาว</span>
                        </motion.div>

                        <motion.h1
                            initial={{ opacity: 0, scale: 0.95 }}
                            animate={{ opacity: 1, scale: 1 }}
                            className="text-3xl md:text-5xl font-outfit font-black tracking-tighter text-white"
                        >
                            HoRa<span className="text-transparent bg-clip-text bg-gradient-to-br from-gold via-yellow-200 to-yellow-600">69</span>
                        </motion.h1>

                        <motion.p
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            transition={{ delay: 0.2 }}
                            className="text-[13px] md:text-sm text-gray-400 font-outfit max-w-[280px] leading-relaxed"
                        >
                            สัมผัสประสบการณ์โหราศาสตร์ไทยที่แม่นยำที่สุด
                            ผสานดาราศาสตร์สากลในรูปแบบ <span className="text-gold/80 italic">Premium Visionary</span>
                        </motion.p>
                    </section>

                    {/* Input Form Section */}
                    <motion.div
                        initial={{ opacity: 0, y: 30 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.4 }}
                        className="glass-premium p-4 md:p-5 rounded-xl space-y-3 border border-white/5 shadow-2xl shadow-gold/5"
                    >
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                            <div className="space-y-1">
                                <label className="text-[8px] font-outfit font-bold uppercase tracking-widest text-gray-500 flex items-center space-x-1.5">
                                    <Calendar size={10} />
                                    <span>Birth Date</span>
                                </label>
                                <input
                                    type="date"
                                    value={formData.birth_date}
                                    onChange={(e) => setFormData({ ...formData, birth_date: e.target.value })}
                                    className="w-full bg-white/5 border border-white/10 rounded-lg px-2.5 py-1.5 text-white focus:outline-none focus:ring-1 focus:ring-gold/30 transition-all font-outfit text-[11px]"
                                />
                            </div>

                            <div className="space-y-1">
                                <label className="text-[8px] font-outfit font-bold uppercase tracking-widest text-gray-500 flex items-center space-x-1.5">
                                    <Clock size={10} />
                                    <span>Birth Time</span>
                                </label>
                                <input
                                    type="time"
                                    value={formData.birth_time}
                                    onChange={(e) => setFormData({ ...formData, birth_time: e.target.value })}
                                    className="w-full bg-white/5 border border-white/10 rounded-lg px-2.5 py-1.5 text-white focus:outline-none focus:ring-1 focus:ring-gold/30 transition-all font-outfit text-[11px]"
                                />
                            </div>
                        </div>

                        <button
                            onClick={handleCalculate}
                            disabled={loading}
                            className="w-full bg-gradient-to-br from-gold via-yellow-400 to-yellow-600 text-black font-outfit font-black py-2.5 rounded-lg hover:shadow-[0_0_15px_rgba(212,175,55,0.4)] active:scale-[0.97] disabled:opacity-50 transition-all flex items-center justify-center space-x-2 text-[10px] uppercase tracking-widest"
                        >
                            {loading ? "Calculating..." : "Analyze My Destiny"}
                        </button>
                    </motion.div>
                </div>

                {/* Right Side: Zodiac Wheel or Results */}
                <div className="flex flex-col items-center justify-center space-y-3">
                    <div className="relative group">
                        <div className="absolute inset-0 bg-gold/5 blur-[30px] rounded-full group-hover:bg-gold/10 transition-all duration-1000" />
                        <ZodiacWheel
                            planets={chartData?.planets}
                            ascendant={chartData?.ascendant}
                        />
                    </div>

                    {chartData?.houses?.houses && (
                        <motion.div
                            initial={{ opacity: 0, scale: 0.9 }}
                            animate={{ opacity: 1, scale: 1 }}
                            className="glass p-3 rounded-lg w-full max-w-[240px] text-center border border-white/5"
                        >
                            <h3 className="font-outfit font-black text-gold text-[9px] uppercase tracking-[0.2em] mb-1.5">Analysis Report</h3>
                            <div className="flex justify-between items-center text-[9px] font-outfit">
                                <span className="text-gray-500">ลัคนาสถิตราศี:</span>
                                <span className="text-white font-bold">{chartData.houses.houses[0].zodiac_sign}</span>
                            </div>
                            <div className="flex justify-between items-center text-[9px] font-outfit mt-1">
                                <span className="text-gray-500">พิกัดท้องฟ้า (Lagn):</span>
                                <span className="text-gold font-bold">{chartData.ascendant?.toFixed(2)}°</span>
                            </div>
                        </motion.div>
                    )}
                </div>
            </div>

            {/* Footer / Vision */}
            <p className="text-center text-white/20 font-outfit text-[10px] uppercase tracking-[0.3em] font-bold mt-10">
                Standards: Swiss Ephemeris • Sidereal • Lahiri
            </p>
        </main>
    );
}
