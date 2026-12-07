import type { Metadata } from "next";
import { Bricolage_Grotesque, Hind } from "next/font/google";
import { AppHeader } from "@/components/AppHeader";
import { ThemeHydrator } from "@/components/ThemeHydrator";
import "@/styles/globals.css";

const display = Bricolage_Grotesque({
  subsets: ["latin"],
  variable: "--font-display",
  weight: ["700", "800"],
});

const body = Hind({
  subsets: ["latin", "devanagari"],
  variable: "--font-body",
  weight: ["400", "500"],
});

export const metadata: Metadata = {
  title: "Vaani",
  description: "Speak your thoughts. Get sharper every day.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${display.variable} ${body.variable}`}>
      <body className={`${body.className} antialiased`}>
        <ThemeHydrator />
        <AppHeader />
        {children}
      </body>
    </html>
  );
}
