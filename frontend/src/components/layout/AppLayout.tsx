import { useEffect, useRef, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import {
  BookOpen,
  FileText,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquare,
  X,
} from "lucide-react";
import { useAuth } from "../../hooks/useAuth";

const navigationItems = [
  { name: "Overview", path: "/", icon: LayoutDashboard },
  { name: "My documents", path: "/documents", icon: FileText },
  { name: "AI assistant", path: "/assistant", icon: MessageSquare },
];

const pageDetails: Record<string, { title: string; description: string }> = {
  "/": { title: "Your learning workspace", description: "A calmer place to make progress with your course material." },
  "/documents": { title: "Your documents", description: "Manage the lecture material saved in your library." },
  "/assistant": { title: "AI study assistant", description: "Ask grounded questions about your lecture material." },
};

function AppLayout() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const menuTriggerRef = useRef<HTMLButtonElement>(null);
  const mobileDialogRef = useRef<HTMLElement>(null);
  const wasMobileMenuOpen = useRef(false);
  const [signOutError, setSignOutError] = useState("");
  const { user, signOut } = useAuth();
  const { pathname } = useLocation();
  const page = pageDetails[pathname] ?? pageDetails["/"];

  const handleSignOut = async () => {
    setSignOutError("");
    try {
      await signOut();
    } catch {
      setSignOutError("Could not sign out. Please try again.");
    }
  };

  useEffect(() => {
    if (!mobileMenuOpen) {
      if (wasMobileMenuOpen.current) {
        menuTriggerRef.current?.focus();
        wasMobileMenuOpen.current = false;
      }
      return;
    }

    wasMobileMenuOpen.current = true;
    mobileDialogRef.current?.querySelector<HTMLElement>(
      "button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex='-1'])",
    )?.focus();
  }, [mobileMenuOpen]);

  const handleDialogKeyDown = (event: React.KeyboardEvent<HTMLElement>) => {
    if (event.key === "Escape") {
      event.preventDefault();
      setMobileMenuOpen(false);
      return;
    }

    if (event.key !== "Tab") return;

    const focusableElements = mobileDialogRef.current?.querySelectorAll<HTMLElement>(
      "button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex='-1'])",
    );
    if (!focusableElements?.length) {
      event.preventDefault();
      mobileDialogRef.current?.focus();
      return;
    }

    const firstElement = focusableElements[0];
    const lastElement = focusableElements[focusableElements.length - 1];
    if (event.shiftKey && document.activeElement === firstElement) {
      event.preventDefault();
      lastElement.focus();
    } else if (!event.shiftKey && document.activeElement === lastElement) {
      event.preventDefault();
      firstElement.focus();
    }
  };

  const sidebar = (
    <div className="flex h-full flex-col bg-white">
      <div className="flex h-[76px] items-center justify-between border-b border-slate-100 px-5">
        <div className="flex items-center gap-3">
          <div className="flex size-10 items-center justify-center rounded-xl bg-blue-600 text-white shadow-sm shadow-blue-200">
            <GraduationCap size={22} aria-hidden="true" />
          </div>
          <div>
            <p className="text-[15px] font-bold tracking-tight text-slate-950">UniRAG</p>
            <p className="text-xs text-slate-500">Study with context</p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => setMobileMenuOpen(false)}
          className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 md:hidden"
          aria-label="Close navigation menu"
        >
          <X size={20} />
        </button>
      </div>

      <div className="flex-1 px-3 py-6">
        <p className="mb-2 px-3 text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">Workspace</p>
        <nav aria-label="Main navigation" className="space-y-1">
          {navigationItems.map(({ name, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              end={path === "/"}
              onClick={() => setMobileMenuOpen(false)}
              className={({ isActive }) => `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive ? "bg-blue-50 text-blue-700" : "text-slate-600 hover:bg-slate-50 hover:text-slate-950"
              }`}
            >
              <Icon size={18} strokeWidth={1.8} aria-hidden="true" />
              {name}
            </NavLink>
          ))}
        </nav>

        <div className="mt-8">
          <p className="mb-2 px-3 text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">Study tools</p>
          <div className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm text-slate-400" title="More study tools are planned">
            <BookOpen size={18} strokeWidth={1.8} aria-hidden="true" />
            Resources <span className="ml-auto text-[10px] font-medium uppercase tracking-wide">Soon</span>
          </div>
        </div>
      </div>

      <div className="border-t border-slate-100 p-3">
        <div className="flex items-center gap-3 rounded-xl bg-slate-50 p-3">
          <div className="flex size-9 shrink-0 items-center justify-center rounded-full bg-blue-100 text-sm font-semibold uppercase text-blue-700">{user?.email?.[0] ?? "U"}</div>
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-slate-800">{user?.email ?? "Student"}</p>
            <p className="truncate text-xs text-slate-500">Personal workspace</p>
          </div>
          <button type="button" onClick={() => void handleSignOut()} className="ml-auto shrink-0 rounded-lg p-2 text-slate-400 transition hover:bg-white hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500" aria-label="Sign out" title="Sign out">
            <LogOut size={17} aria-hidden="true" />
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <aside className="fixed inset-y-0 left-0 z-30 hidden w-[252px] border-r border-slate-200 md:block">
        {sidebar}
      </aside>

      <div className={`fixed inset-0 z-50 md:hidden ${mobileMenuOpen ? "" : "hidden"}`}>
          <button
            type="button"
            aria-label="Close navigation menu"
            onClick={() => setMobileMenuOpen(false)}
            className="absolute inset-0 bg-slate-950/35"
          />
          <aside
            id="mobile-navigation-dialog"
            ref={mobileDialogRef}
            role="dialog"
            aria-modal="true"
            aria-label="Primary navigation"
            tabIndex={-1}
            onKeyDown={handleDialogKeyDown}
            className="absolute inset-y-0 left-0 w-[min(84vw,300px)] shadow-2xl"
          >{sidebar}</aside>
      </div>

      <div className="min-h-screen md:pl-[252px]" inert={mobileMenuOpen}>
        <header className="sticky top-0 z-20 flex min-h-[76px] items-center justify-between border-b border-slate-200 bg-white/95 px-4 backdrop-blur sm:px-6 lg:px-9">
          <div className="flex min-w-0 items-center gap-3">
            <button
              ref={menuTriggerRef}
              type="button"
              onClick={() => setMobileMenuOpen(true)}
              className="rounded-xl border border-slate-200 p-2 text-slate-600 hover:bg-slate-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 md:hidden"
              aria-label={mobileMenuOpen ? "Close navigation menu" : "Open navigation menu"}
              aria-expanded={mobileMenuOpen}
              aria-controls="mobile-navigation-dialog"
              aria-haspopup="dialog"
            >
              <Menu size={19} />
            </button>
            <div className="min-w-0">
              <h1 className="truncate text-base font-semibold tracking-tight text-slate-950 sm:text-lg">{page.title}</h1>
              <p className="hidden truncate text-xs text-slate-500 sm:block">{page.description}</p>
            </div>
          </div>
          <div className="ml-3 flex size-9 shrink-0 items-center justify-center rounded-full border border-blue-100 bg-blue-50 text-sm font-semibold uppercase text-blue-700" aria-label={user?.email ?? "Student profile"}>{user?.email?.[0] ?? "U"}</div>
        </header>

        {signOutError && <p role="alert" className="mx-auto mt-3 max-w-[1440px] px-4 text-sm text-red-700 sm:px-6 lg:px-9">{signOutError}</p>}

        <main className="mx-auto w-full max-w-[1440px] px-4 py-6 sm:px-6 sm:py-8 lg:px-9">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export default AppLayout;
