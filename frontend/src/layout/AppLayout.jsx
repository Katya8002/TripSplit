import { NavLink, Outlet, useLocation } from "react-router-dom";

export default function AppLayout() {
  const { pathname } = useLocation();

  return (
    <div className="layout">
      <aside className="sidebar">
        <p className="brand">TripSplit</p>
        <nav>
          <NavLink to="/trips">Мої поїздки</NavLink>
        </nav>
      </aside>
      <main className="content">
        {pathname === "/trips" && (
          <section className="hero">
            <h1>Плануй подорожі разом!</h1>
            <p>Ідеї, розклад, витрати й нагадування в одному місці</p>
          </section>
        )}
        <div className="page">
          <Outlet />
        </div>
      </main>
    </div>
  );
}