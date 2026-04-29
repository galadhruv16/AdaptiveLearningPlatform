import "./globals.css";
import type { Metadata } from "next";
import Link from "next/link";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Adaptive Learning Platform",
  description: "Grounded subjective question generation",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <main>
          <section>
            <h1>Adaptive Learning Platform</h1>
            <nav style={{ display: "flex", gap: "1rem", flexWrap: "wrap" }}>
              <Link href="/">Home</Link>
              <Link href="/register">Register</Link>
              <Link href="/login">Login</Link>
              <Link href="/dashboard">Dashboard</Link>
              <Link href="/upload">Upload</Link>
              <Link href="/generate">Generate</Link>
              <Link href="/history">History</Link>
              <Link href="/questions">Questions</Link>
              <Link href="/admin">Admin</Link>
            </nav>
          </section>
          {children}
        </main>
      </body>
    </html>
  );
}
