import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Fraud Investigation Agent",
  description: "Autonomous multi-tool investigation system for fraud detection, scoring, and reporting. Analyzes business registrations, licenses, property records, court records, and more.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-slate-100 text-slate-900 antialiased">{children}</body>
    </html>
  );
}
