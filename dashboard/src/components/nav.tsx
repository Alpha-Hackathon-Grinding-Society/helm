"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const LINKS = [
  { href: "/", label: "Overview" },
  { href: "/cycles", label: "Cycles" },
  { href: "/policy", label: "Policy" },
  { href: "/backtest", label: "Backtest" },
];

export function Nav() {
  const pathname = usePathname();
  return (
    <nav className="nav" aria-label="Sections">
      {LINKS.map(({ href, label }) => {
        const current = href === "/" ? pathname === "/" : pathname.startsWith(href);
        return (
          <Link key={href} href={href} aria-current={current ? "page" : undefined}>
            {label}
          </Link>
        );
      })}
      <Link className="nav-try" href="/try" aria-current={pathname.startsWith("/try") ? "page" : undefined}>
        Try your limits
      </Link>
      <a href="https://github.com/Alpha-Hackathon-Grinding-Society/helm" target="_blank" rel="noreferrer">
        GitHub ↗
      </a>
    </nav>
  );
}

/** The one primary action in the navigation; it reads as current on /try. */
export function TryButton() {
  const pathname = usePathname();
  return (
    <Link
      className="button primary"
      href="/try"
      aria-current={pathname.startsWith("/try") ? "page" : undefined}
    >
      Try your limits
    </Link>
  );
}
