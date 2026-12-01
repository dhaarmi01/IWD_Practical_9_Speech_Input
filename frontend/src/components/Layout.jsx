import { NavLink, Outlet } from "react-router-dom";
import { useEffect, useState } from "react";
import { useTheme } from "../hooks/useTheme";
import { api } from "../api/client";

const LINKS = [
  ["/", "Home"],
  ["/sentiment", "Sentiment"],
  ["/iris", "Iris"],
  ["/image", "Image"],
  ["/performance", "Performance"],
  ["/history", "History"],
];

export default function Layout() {
  const { theme, toggle } = useTheme();
  const [health, setHealth] = useState(null);

  useEffect(() => {
    api.health()
      .then((data) => setHealth(data))
      .catch(() => setHealth({ status: "down" }));
  }, []);

  const ok = health?.status === "ok";

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="lockup">
          <span className="given">Dhaarmi</span>
          <span className="surname">Kanjiya</span>
          <span className="tag">Intelligent Lab</span>
        </div>
        <nav className="nav">
          {LINKS.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === "/"} className={({ isActive }) => (isActive ? "active" : "")}>
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-foot">
          <div className="mono muted">
            <span className={`status-dot ${ok ? "ok" : health ? "bad" : ""}`} />
            {ok ? "API connected" : health ? "API unreachable" : "Checking API…"}
          </div>
          <button type="button" className="theme-btn" onClick={toggle}>
            {theme === "dark" ? "Light theme" : "Dark theme"}
          </button>
        </div>
      </aside>
      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
