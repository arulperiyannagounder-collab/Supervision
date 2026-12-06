import { lazy, Suspense } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { MotionConfig } from 'motion/react';
import { AppShell } from './components/layout/AppShell';
import { ErrorBoundary } from './components/ui/ErrorBoundary';
import { useHealth } from './hooks/useHealth';

const BenchmarkLabPage = lazy(() =>
  import('./pages/BenchmarkLabPage').then((module) => ({ default: module.BenchmarkLabPage })),
);
const DashboardPage = lazy(() =>
  import('./pages/DashboardPage').then((module) => ({ default: module.DashboardPage })),
);
const EngineExplorerPage = lazy(() =>
  import('./pages/EngineExplorerPage').then((module) => ({ default: module.EngineExplorerPage })),
);
const InspectionPage = lazy(() =>
  import('./pages/InspectionPage').then((module) => ({ default: module.InspectionPage })),
);
const OverviewPage = lazy(() =>
  import('./pages/OverviewPage').then((module) => ({ default: module.OverviewPage })),
);
const ReportsPage = lazy(() =>
  import('./pages/ReportsPage').then((module) => ({ default: module.ReportsPage })),
);
const TaskFactoryPage = lazy(() =>
  import('./pages/TaskFactoryPage').then((module) => ({ default: module.TaskFactoryPage })),
);

function PageLoading() {
  return (
    <div className="p-6 text-sm text-slate-400" role="status" aria-live="polite">
      Loading page…
    </div>
  );
}

export function App() {
  const { health, loading, error, refresh } = useHealth();

  return (
    <MotionConfig reducedMotion="user">
      <ErrorBoundary fallbackTitle="Application Error">
      <BrowserRouter>
        <Routes>
          <Route
            element={
              <AppShell
                health={health}
                healthLoading={loading}
                healthError={error}
                onRefreshHealth={refresh}
              />
            }
          >
            <Route
              path="/"
              element={
                <Suspense fallback={<PageLoading />}>
                  <OverviewPage health={health} onRefreshHealth={refresh} />
                </Suspense>
              }
            />
            <Route
              path="/dashboard"
              element={
                <Suspense fallback={<PageLoading />}>
                  <DashboardPage />
                </Suspense>
              }
            />
            <Route
              path="/factory"
              element={
                <Suspense fallback={<PageLoading />}>
                  <TaskFactoryPage onTasksChanged={refresh} />
                </Suspense>
              }
            />
            <Route
              path="/explorer"
              element={
                <Suspense fallback={<PageLoading />}>
                  <EngineExplorerPage />
                </Suspense>
              }
            />
            <Route
              path="/inspect"
              element={
                <Suspense fallback={<PageLoading />}>
                  <InspectionPage />
                </Suspense>
              }
            />
            <Route
              path="/benchmark"
              element={
                <Suspense fallback={<PageLoading />}>
                  <BenchmarkLabPage health={health} onRunCompleted={refresh} />
                </Suspense>
              }
            />
            <Route
              path="/reports"
              element={
                <Suspense fallback={<PageLoading />}>
                  <ReportsPage health={health} />
                </Suspense>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </ErrorBoundary>
    </MotionConfig>
  );
}

export default App;
