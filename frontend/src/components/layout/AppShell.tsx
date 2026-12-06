import { useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import { AnimatePresence, motion } from 'motion/react';
import {
  Activity,
  Box,
  ChevronLeft,
  ChevronRight,
  Cpu,
  FileBarChart2,
  FlaskConical,
  Home,
  LayoutDashboard,
  Menu,
  Moon,
  RefreshCw,
  ScanEye,
  Sun,
  X,
} from 'lucide-react';
import type { HealthResponse } from '../../types/api';
import { StatusBadge } from '../ui/StatusBadge';

interface AppShellProps {
  health: HealthResponse | null;
  healthLoading: boolean;
  healthError: string | null;
  onRefreshHealth: () => void;
}

const NAV_ITEMS = [
  { to: '/', label: 'Overview', icon: Home, code: '01' },
  { to: '/dashboard', label: 'Command', icon: LayoutDashboard, code: '02' },
  { to: '/factory', label: 'Task Factory', icon: Cpu, code: '03' },
  { to: '/explorer', label: 'Engine 3D', icon: Box, code: '04' },
  { to: '/inspect', label: 'AI Inspection', icon: ScanEye, code: '05' },
  { to: '/benchmark', label: 'Benchmark Lab', icon: FlaskConical, code: '06' },
  { to: '/reports', label: 'Reports & Docs', icon: FileBarChart2, code: '07' },
];

export function AppShell({
  health,
  healthLoading,
  healthError,
  onRefreshHealth,
}: AppShellProps) {
  const [theme, setTheme] = useState<'light' | 'dark'>(() => {
    try {
      return localStorage.getItem('autosight-theme') === 'dark' ? 'dark' : 'light';
    } catch {
      return 'light';
    }
  });
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const currentPage = NAV_ITEMS.find((item) => item.to === location.pathname)?.label ?? 'AutoSight AI';

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try {
      localStorage.setItem('autosight-theme', theme);
    } catch {
      // Theme remains available for this session when storage is disabled.
    }
  }, [theme]);

  const renderNavLinks = (isCollapsed: boolean, onClickItem?: () => void) => (
    <nav className="flex flex-col gap-1 px-2.5 py-3" aria-label="Primary Navigation">
      {NAV_ITEMS.map((item) => {
        const Icon = item.icon;
        return (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            onClick={onClickItem}
            className={({ isActive }) =>
              `group flex items-center gap-3 rounded-md px-2.5 py-2 text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-cyan-500/10 text-cyan-300 border border-cyan-500/30'
                  : 'text-slate-400 hover:bg-slate-800/50 hover:text-slate-100 border border-transparent'
              }`
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            {!isCollapsed && (
              <span className="flex flex-1 items-center justify-between truncate">
                <span>{item.label}</span>
                <span className="font-mono text-[10px] text-slate-600 group-hover:text-slate-400">
                  {item.code}
                </span>
              </span>
            )}
          </NavLink>
        );
      })}
    </nav>
  );

  return (
    <div className="flex min-h-screen bg-app text-slate-100">
      {/* Desktop Sidebar */}
      <motion.aside
        initial={false}
        animate={{ width: collapsed ? 68 : 240 }}
        transition={{ duration: 0.2, ease: [0.22, 1, 0.36, 1] }}
        className="hidden md:flex flex-col border-r border-line bg-sidebar shrink-0 sticky top-0 h-screen"
      >
        <div className="flex h-14 items-center justify-between border-b border-line px-3.5">
          {!collapsed && (
            <div className="flex items-center gap-2.5 overflow-hidden">
              <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded border border-cyan-500/40 bg-cyan-500/10 text-cyan-300">
                <Activity className="h-4 w-4" />
              </div>
              <div className="leading-tight">
                <div className="text-xs font-semibold tracking-wider uppercase text-slate-100">
                  AutoSight AI
                </div>
                <div className="font-mono text-[10px] text-slate-500">VTF v2.0</div>
              </div>
            </div>
          )}
          <button
            type="button"
            onClick={() => setCollapsed((c) => !c)}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            className="rounded p-1.5 text-slate-400 hover:bg-slate-800/60 hover:text-slate-100 transition-colors"
          >
            {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
          </button>
        </div>

        <div className="flex-1 overflow-y-auto">{renderNavLinks(collapsed)}</div>

        {!collapsed && (
          <div className="border-t border-line p-3 text-[11px] text-slate-500">
            <div className="font-mono uppercase tracking-wider text-slate-400">Gateway</div>
            <div className="mt-1 truncate font-mono text-slate-300">
              {health?.nvidia_model || 'nvidia/nemotron-3.5-super-vl-120b-a12b'}
            </div>
            <div className="mt-2">
              {health?.nvidia_ready ? (
                <StatusBadge tone="cyan" dot>
                  VLM Configured
                </StatusBadge>
              ) : (
                <StatusBadge tone="amber" dot>
                  Offline Mode
                </StatusBadge>
              )}
            </div>
          </div>
        )}
      </motion.aside>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {mobileOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex md:hidden bg-black/70"
            onClick={() => setMobileOpen(false)}
          >
            <motion.aside
              initial={{ x: -260 }}
              animate={{ x: 0 }}
              exit={{ x: -260 }}
              transition={{ duration: 0.2 }}
              onClick={(e) => e.stopPropagation()}
              className="flex w-64 flex-col border-r border-line bg-sidebar h-full"
            >
              <div className="flex h-14 items-center justify-between border-b border-line px-4">
                <span className="text-xs font-semibold tracking-wider uppercase text-slate-100">
                  AutoSight AI
                </span>
                <button
                  type="button"
                  onClick={() => setMobileOpen(false)}
                  aria-label="Close menu"
                  className="rounded p-1 text-slate-400 hover:text-slate-100"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
              {renderNavLinks(false, () => setMobileOpen(false))}
            </motion.aside>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Main Content Column */}
      <div className="flex flex-1 flex-col min-w-0">
        {/* Top Telemetry Bar */}
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-line bg-header/95 backdrop-blur px-4 lg:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation menu"
              className="rounded p-1.5 text-slate-400 hover:bg-slate-800 hover:text-slate-100 md:hidden"
            >
              <Menu className="h-5 w-5" />
            </button>
            <span className="font-semibold tracking-tight text-slate-100">
              {currentPage}
            </span>
          </div>

          <div className="flex items-center gap-2.5">
            {healthError ? (
              <StatusBadge tone="rose" dot>
                API Disconnected
              </StatusBadge>
            ) : health?.nvidia_ready ? (
              <StatusBadge tone="cyan" dot>
                VLM Configured
              </StatusBadge>
            ) : (
              <StatusBadge tone="amber" dot>
                Offline Validation
              </StatusBadge>
            )}

            {health && (
              <span className="hidden lg:inline-flex items-center rounded border border-line bg-panel px-2.5 py-1 font-mono text-[11px] text-slate-300">
                Tasks: {health.total_tasks} · Validated: {health.validated_tasks}
              </span>
            )}

            <button
              type="button"
              onClick={() => setTheme((current) => current === 'light' ? 'dark' : 'light')}
              aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`}
              title={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`}
              className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-line-strong bg-panel text-slate-500 transition-colors hover:text-cyan-500"
            >
              {theme === 'light' ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
            </button>
            <button
              type="button"
              onClick={onRefreshHealth}
              disabled={healthLoading}
              aria-label="Refresh system status"
              className="inline-flex items-center gap-1.5 rounded border border-line bg-panel px-2.5 py-1 font-mono text-[11px] text-slate-300 hover:border-cyan-500/40 hover:text-cyan-200 transition-colors disabled:opacity-50"
            >
              <RefreshCw className={`h-3 w-3 ${healthLoading ? 'animate-spin' : ''}`} />
              <span className="hidden sm:inline">Sync</span>
            </button>
          </div>
        </header>

        {/* Page Body */}
        <main className="flex-1 bg-cockpit-grid p-4 lg:p-6">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.18 }}
            className="mx-auto max-w-7xl"
          >
            <Outlet />
          </motion.div>
        </main>
      </div>
    </div>
  );
}
