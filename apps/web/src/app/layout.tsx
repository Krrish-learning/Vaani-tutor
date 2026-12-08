import type { Metadata } from "next";
import { AppHeader } from "@/components/AppHeader";
import { ThemeHydrator } from "@/components/ThemeHydrator";
import "@/styles/globals.css";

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
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Hind:wght@400;500&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="antialiased">
        <ThemeHydrator />
        <AppHeader />
        {children}
      </body>
    </html>
  );
}
