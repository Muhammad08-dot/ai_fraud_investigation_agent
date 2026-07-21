'use client';

import { RedFlagItem } from '@/lib/types';

interface RedFlagsListProps {
  redFlags: RedFlagItem[];
}

export default function RedFlagsList({ redFlags }: RedFlagsListProps) {
  const getSeverityStyles = (severity: string) => {
    switch (severity) {
      case 'critical':
        return {
          bg: 'bg-red-50',
          border: 'border-red-200',
          badge: 'bg-red-600 text-white',
          icon: '🚨',
        };
      case 'high':
        return {
          bg: 'bg-orange-50',
          border: 'border-orange-200',
          badge: 'bg-orange-500 text-white',
          icon: '⚠️',
        };
      case 'medium':
        return {
          bg: 'bg-yellow-50',
          border: 'border-yellow-200',
          badge: 'bg-yellow-500 text-white',
          icon: '⚡',
        };
      default:
        return {
          bg: 'bg-slate-50',
          border: 'border-slate-200',
          badge: 'bg-slate-500 text-white',
          icon: 'ℹ️',
        };
    }
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'identity':
        return '👤';
      case 'address':
        return '📍';
      case 'license':
        return '📜';
      case 'legal':
        return '⚖️';
      case 'digital':
        return '🌐';
      case 'business':
        return '🏢';
      case 'network':
        return '🔗';
      default:
        return '🔍';
    }
  };

  if (redFlags.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-slate-800 mb-4">Red Flags</h3>
        <div className="text-center py-8">
          <span className="text-4xl">✅</span>
          <p className="mt-2 text-slate-600">No red flags detected</p>
        </div>
      </div>
    );
  }

  const criticalCount = redFlags.filter(f => f.severity === 'critical').length;
  const highCount = redFlags.filter(f => f.severity === 'high').length;
  const mediumCount = redFlags.filter(f => f.severity === 'medium').length;
  const lowCount = redFlags.filter(f => f.severity === 'low').length;

  return (
    <div className="bg-white rounded-xl shadow-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-bold text-slate-800">
          Red Flags ({redFlags.length})
        </h3>
        <div className="flex gap-2 text-xs">
          {criticalCount > 0 && (
            <span className="px-2 py-1 bg-red-100 text-red-700 rounded-full font-medium">
              {criticalCount} Critical
            </span>
          )}
          {highCount > 0 && (
            <span className="px-2 py-1 bg-orange-100 text-orange-700 rounded-full font-medium">
              {highCount} High
            </span>
          )}
          {mediumCount > 0 && (
            <span className="px-2 py-1 bg-yellow-100 text-yellow-700 rounded-full font-medium">
              {mediumCount} Medium
            </span>
          )}
          {lowCount > 0 && (
            <span className="px-2 py-1 bg-slate-100 text-slate-700 rounded-full font-medium">
              {lowCount} Low
            </span>
          )}
        </div>
      </div>

      <div className="space-y-3 max-h-[500px] overflow-y-auto">
        {redFlags.map((flag) => {
          const styles = getSeverityStyles(flag.severity);
          return (
            <div
              key={flag.id}
              className={`${styles.bg} ${styles.border} border rounded-lg p-4`}
            >
              <div className="flex items-start gap-3">
                <span className="text-xl">{styles.icon}</span>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1 flex-wrap">
                    <span className={`text-xs px-2 py-0.5 rounded-full font-semibold uppercase ${styles.badge}`}>
                      {flag.severity}
                    </span>
                    <span className="text-xs px-2 py-0.5 bg-slate-200 text-slate-700 rounded-full capitalize flex items-center gap-1">
                      {getCategoryIcon(flag.category)} {flag.category}
                    </span>
                    {flag.fraudPattern && (
                      <span className="text-xs px-2 py-0.5 bg-purple-100 text-purple-700 rounded-full">
                        Pattern: {flag.fraudPattern.replace(/_/g, ' ')}
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-slate-800 font-medium">
                    {flag.description}
                  </p>
                  {flag.evidenceRefs && flag.evidenceRefs.length > 0 && (
                    <p className="text-xs text-slate-500 mt-1">
                      Evidence: {flag.evidenceRefs.join(', ')}
                    </p>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
