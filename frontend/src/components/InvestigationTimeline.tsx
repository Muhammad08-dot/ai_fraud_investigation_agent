'use client';

import { ToolCallRecord } from '@/lib/types';

interface InvestigationTimelineProps {
  toolCalls: ToolCallRecord[];
}

export default function InvestigationTimeline({ toolCalls }: InvestigationTimelineProps) {
  const getStatusStyles = (status: string) => {
    switch (status) {
      case 'completed':
        return { bg: 'bg-green-500', ring: 'ring-green-200' };
      case 'failed':
        return { bg: 'bg-red-500', ring: 'ring-red-200' };
      case 'running':
        return { bg: 'bg-blue-500 animate-pulse', ring: 'ring-blue-200' };
      default:
        return { bg: 'bg-slate-400', ring: 'ring-slate-200' };
    }
  };

  const getToolIcon = (toolNumber: number) => {
    const icons: Record<number, string> = {
      1: '🏢',
      2: '📜',
      3: '🏠',
      4: '📷',
      5: '⚖️',
      6: '📰',
      7: '🔍',
    };
    return icons[toolNumber] || '🔧';
  };

  const sortedCalls = [...toolCalls].sort((a, b) => a.toolNumber - b.toolNumber);

  return (
    <div className="bg-white rounded-xl shadow-lg p-6">
      <h3 className="text-lg font-bold text-slate-800 mb-4">Investigation Timeline</h3>
      
      <div className="relative">
        {/* Vertical line */}
        <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-slate-200" />

        <div className="space-y-4">
          {sortedCalls.map((call, index) => {
            const styles = getStatusStyles(call.status);
            const latency = call.completedAt && call.startedAt
              ? new Date(call.completedAt).getTime() - new Date(call.startedAt).getTime()
              : null;

            return (
              <div key={call.id} className="relative flex items-start gap-4 pl-8">
                {/* Dot on timeline */}
                <div
                  className={`absolute left-2 w-4 h-4 rounded-full ${styles.bg} ring-4 ${styles.ring}`}
                  style={{ transform: 'translateX(-50%)' }}
                />

                {/* Content */}
                <div className="flex-1 bg-slate-50 rounded-lg p-3 border border-slate-200">
                  <div className="flex items-center justify-between mb-1">
                    <div className="flex items-center gap-2">
                      <span className="text-lg">{getToolIcon(call.toolNumber)}</span>
                      <span className="font-semibold text-slate-800">
                        Tool {call.toolNumber}: {call.tool}
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      {latency !== null && (
                        <span className="text-xs text-slate-500">
                          {latency}ms
                        </span>
                      )}
                      <span
                        className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                          call.status === 'completed'
                            ? 'bg-green-100 text-green-700'
                            : call.status === 'failed'
                            ? 'bg-red-100 text-red-700'
                            : 'bg-blue-100 text-blue-700'
                        }`}
                      >
                        {call.status}
                      </span>
                    </div>
                  </div>

                  {/* Tool output summary */}
                  {call.output && (
                    <div className="mt-2">
                      <details className="text-xs">
                        <summary className="cursor-pointer text-slate-600 hover:text-slate-800">
                          View raw output
                        </summary>
                        <pre className="mt-2 p-2 bg-slate-100 rounded text-slate-700 overflow-x-auto max-h-40">
                          {JSON.stringify(call.output, null, 2)}
                        </pre>
                      </details>
                    </div>
                  )}

                  {call.errorMessage && (
                    <p className="mt-1 text-xs text-red-600">
                      Error: {call.errorMessage}
                    </p>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
