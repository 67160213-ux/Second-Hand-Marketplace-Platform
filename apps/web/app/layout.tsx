import "./globals.css";
import { Navbar } from "@/components/Navbar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "2HandToYou — Open-Source AI Second-Hand Marketplace",
  description: "Next-generation second-hand marketplace powered by native AI valuation, perceptual hashing, and smart descriptions.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-slate-50 text-slate-900 min-h-screen flex flex-col font-sans antialiased">
        <Navbar />
        <main className="flex-1">{children}</main>
        <footer className="bg-white border-t border-slate-200 py-8 text-center text-sm text-slate-500">
          <p>© {new Date().getFullYear()} 2HandToYou. Open-source platform released under Apache 2.0 License.</p>
        </footer>
      </body>
    </html>
  );
}

