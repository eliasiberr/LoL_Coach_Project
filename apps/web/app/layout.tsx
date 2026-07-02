import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI LoL Coach",
  description: "Post-game reviewed moment coaching for ranked League players."
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
