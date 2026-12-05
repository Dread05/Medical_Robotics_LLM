import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MedRob AI | Knowledge Assistant",
  description:
    "An educational AI assistant for robotics, medical knowledge and medical robotics.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}