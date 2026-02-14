import type { Metadata } from "next";
import { Inter, Outfit } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const outfit = Outfit({ subsets: ["latin"], variable: "--font-outfit" });

export const metadata: Metadata = {
    title: "HoRa69 | เว็บโหราศาสตร์ไทยระดับพรีเมียม",
    description: "คำนวณและทำนายชีวิตด้วยหลักโหราศาสตร์ไทยที่มีความแม่นยำสูง",
};

export default function RootLayout({
    children,
}: Readonly<{
    children: React.ReactNode;
}>) {
    return (
        <html lang="th">
            <body className={`${inter.variable} ${outfit.variable} antialiased selection:bg-purple-500/30`}>
                {children}
            </body>
        </html>
    );
}
