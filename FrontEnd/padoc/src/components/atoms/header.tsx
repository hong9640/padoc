'use client';

import Logo from "./logo";
import LogoutButton from "./logout";
import ThemeSelector from "./themeSelector";
import useAuthStore from "@/store/authStore";

export default function Header() {
  const { isAuthenticated } = useAuthStore();

  return (
    <header style={{
      backgroundColor: "var(--card)",
      height: "clamp(60px, 10vh, 100px)",
      display: "flex",
      alignItems: "center",
      justifyContent: "space-between",
      padding: "0 clamp(10px, 2vw, 30px)",
      borderBottom: "solid rgba(202, 202, 202, 0.51) 1px",
      position: "relative",
      zIndex: 1000,
    }}>
      <div style={{
        display: "flex",
        alignItems: "center",
      }}>
        <Logo />
        <h1 style={{
          fontSize: '2rem',
          color: 'var(--ink)',
          margin: '0 1rem',
          fontWeight: 700,
        }}>PaDoc</h1>
      </div>
      <div style={{
        display: "flex",
        alignItems: "center",
        gap: "12px",
      }}>
        <ThemeSelector />
        {isAuthenticated && <LogoutButton />}
      </div>
    </header>
  );
}
