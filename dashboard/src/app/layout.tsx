import type { Metadata } from "next";
import type { ReactNode } from "react";
import Link from "next/link";
import { Geist_Mono, Hanken_Grotesk } from "next/font/google";
import { Nav, TryButton } from "@/components/nav";
import { ChainStatus } from "@/components/chain-status";
import { HelmMark } from "@/components/icons";
import "./globals.css";

const hanken = Hanken_Grotesk({ subsets: ["latin"], variable: "--font-hanken" });
const geistMono = Geist_Mono({ subsets: ["latin"], variable: "--font-geist-mono" });

export const metadata: Metadata = {
  title: "Helm — the model proposes, the contract decides",
  description:
    "Helm is a stablecoin fund manager: a neural network proposes an allocation for each cycle it answers and a Reactive smart contract decides whether it is allowed to happen.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={`${hanken.variable} ${geistMono.variable}`}>
      <body>
        <a className="skip-link" href="#main">
          Skip to content
        </a>
        <header className="topnav">
          <div className="topnav-inner">
            <Link className="wordmark" href="/" aria-label="Helm, overview">
              <HelmMark />
              <span>HELM</span>
            </Link>
            <Nav />
            <div className="nav-end">
              <ChainStatus />
              <TryButton />
            </div>
          </div>
        </header>
        <div className="shell">
          <main id="main">{children}</main>
          <footer className="footer">
            <span>
              Helm · a neural network proposes, a Reactive contract decides · Base Sepolia and
              Reactive Lasna testnets
            </span>
            <span>
              Machine-readable proof: <a href="/proof.json">/proof.json</a>
            </span>
          </footer>
        </div>
      </body>
    </html>
  );
}
