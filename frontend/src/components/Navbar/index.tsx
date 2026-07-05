import { NavLink } from "react-router-dom";

function Navbar() {
  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `rounded-md px-3 py-2 text-sm font-medium transition-colors ${
      isActive
        ? "bg-purple-100 text-purple-800"
        : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
    }`;

  return (
    <nav className="border-b border-gray-200 bg-white">
      <div className="mx-auto flex max-w-7xl items-center gap-6 px-6 py-3">
        <span className="text-lg font-bold text-purple-700">Promptsmith</span>
        <div className="flex gap-2">
          <NavLink
            data-testid="nav-builder"
            to="/builder"
            className={linkClass}
          >
            Builder
          </NavLink>
          <NavLink
            data-testid="nav-library"
            to="/library"
            className={linkClass}
          >
            Library
          </NavLink>
          <NavLink
            data-testid="nav-stats"
            to="/stats"
            className={linkClass}
          >
            Stats
          </NavLink>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
