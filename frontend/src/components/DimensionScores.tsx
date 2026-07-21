'use client';

import { DimensionScores as DimensionScoresType } from '@/lib/types';

interface DimensionScoresProps {
  scores: DimensionScoresType;
}

const DIMENSION_LABELS: Record<keyof DimensionScoresType, { label: string; icon: string }> = {
  identityIntegrity: { label: 'Identity Integrity', icon: '👤' },
  addressLegitimacy: { label: 'Address Legitimacy', icon: '📍' },
  licenseValidity: { label: 'License Validity', icon: '📜' },
  legalHistory: { label: 'Legal History', icon: '⚖️' },
  digitalAuthenticity: { label: 'Digital Authenticity', icon: '🌐' },
  businessLegitimacy: { label: 'Business Legitimacy', icon: '🏢' },
  networkRisk: { label: 'Network Risk', icon: '🔗' },
};

export default function DimensionScores({ scores }: DimensionScoresProps) {
  const getScoreColor = (score: number) => {
    if (score >= 70) return 'bg-green-500';
    if (score >= 50) return 'bg-yellow-500';
    if (score >= 30) return 'bg-orange-500';
    return 'bg-red-500';
  };

  const getTextColor = (score: number) => {
    if (score >= 70) return 'text-green-600';
    if (score >= 50) return 'text-yellow-600';
    if (score >= 30) return 'text-orange-600';
    return 'text-red-600';
  };

  const getRiskLabel = (score: number) => {
    if (score >= 70) return '✓ LOW RISK';
    if (score >= 50) return '⚠ MEDIUM';
    if (score >= 30) return '⚠ HIGH RISK';
    return '✗ CRITICAL';
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6">
      <h3 className="text-lg font-bold text-slate-800 mb-4">Risk Score Breakdown</h3>
      <div className="space-y-4">
        {(Object.entries(scores) as [keyof DimensionScoresType, number][]).map(([key, score]) => {
          const { label, icon } = DIMENSION_LABELS[key];
          return (
            <div key={key} className="space-y-1">
              <div className="flex items-center justify-between text-sm">
                <span className="flex items-center gap-2">
                  <span>{icon}</span>
                  <span className="font-medium text-slate-700">{label}</span>
                </span>
                <span className={`text-xs font-semibold ${getTextColor(score)}`}>
                  {getRiskLabel(score)}
                </span>
              </div>
              <div className="flex items-center gap-2">
                <div className="flex-1 h-2 bg-slate-200 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${getScoreColor(score)} transition-all duration-500`}
                    style={{ width: `${score}%` }}
                  />
                </div>
                <span className={`text-sm font-bold w-8 text-right ${getTextColor(score)}`}>
                  {Math.round(score)}
                </span>
              </div>
            </div>
          );
        })}
      </div>
      <p className="mt-4 text-xs text-slate-500">
        Higher scores indicate lower fraud risk. Scores below 50 warrant closer review.
      </p>
    </div>
  );
}
