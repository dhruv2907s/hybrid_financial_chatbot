import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "FinanceBot · Quantitative Risk Engine",
  description:
    "Hybrid financial chatbot powered by Groq LLM, PyTorch Temporal Fusion Transformer (TFT), and institutional risk analytics.",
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
