import { Component, type ErrorInfo, type ReactNode } from 'react';
import { AlertTriangle } from 'lucide-react';

interface Props {
  children: ReactNode;
  fallbackTitle?: string;
  fallbackMessage?: string;
}

interface State {
  hasError: boolean;
  errorMessage: string;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false, errorMessage: '' };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, errorMessage: error.message };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('ErrorBoundary caught error:', error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="surface-panel rounded-lg p-6 text-slate-200">
          <div className="flex items-center gap-2.5 text-amber-400">
            <AlertTriangle className="h-5 w-5" />
            <h3 className="text-sm font-semibold uppercase tracking-wider">
              {this.props.fallbackTitle || 'Component Unavailable'}
            </h3>
          </div>
          <p className="mt-2 text-sm text-slate-400">
            {this.props.fallbackMessage || this.state.errorMessage || 'An unexpected rendering error occurred.'}
          </p>
        </div>
      );
    }
    return this.props.children;
  }
}
