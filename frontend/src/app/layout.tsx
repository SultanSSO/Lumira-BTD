import type { Metadata } from "next";
import { Fraunces, Plus_Jakarta_Sans } from "next/font/google";

import { CompareTray } from "@/components/CompareTray";
import { SiteFooter } from "@/components/SiteFooter";
import { SiteHeader } from "@/components/SiteHeader";

import "./globals.css";

const display = Fraunces({
  subsets: ["latin"],
  variable: "--font-fraunces",
  display: "swap",
});

const sans = Plus_Jakarta_Sans({
  subsets: ["latin"],
  variable: "--font-jakarta",
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "Lumira — Kenali isi kuliahnya, bukan cuma namanya",
    template: "%s · Lumira",
  },
  description:
    "Platform independen untuk siswa kelas 12 yang ingin mengenali program studi UGM lewat minat, kepribadian, nilai, dan mata kuliah yang sebenarnya.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="id" className={`${display.variable} ${sans.variable}`}>
      <body className="flex min-h-screen flex-col">
        <SiteHeader />
        <main className="flex-1">{children}</main>
        <CompareTray />
        <SiteFooter />
      </body>
    </html>
  );
}
