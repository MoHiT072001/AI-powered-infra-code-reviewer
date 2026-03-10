import "./globals.css";
import type { ReactNode } from "react";

export const metadata = {
  title: "Terraform AI Infrastructure Analyzer",
  description: "AI-powered Terraform infrastructure code reviewer",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-background text-foreground">
        <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
          <main className="mx-auto max-w-6xl px-4 py-10">{children}</main>
        </div>
      </body>
    </html>
  );
}

