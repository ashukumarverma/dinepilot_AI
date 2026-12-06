import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "DinePilot AI — Restaurant Management & Voice Agent",
  description:
    "Intelligent restaurant management platform with bilingual (English & Hindi) AI voice and chat agent.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
