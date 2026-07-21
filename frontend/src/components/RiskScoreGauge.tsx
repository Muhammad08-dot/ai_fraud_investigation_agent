'use client';

interface RiskScoreGaugeProps {
  score: number;
  riskTier: string;
  size?: 'sm' | 'md' | 'lg';
}

export default function RiskScoreGauge({ score, riskTier, size = 'md' }: RiskScoreGaugeProps) {
  const sizeClasses = {
    sm: 'w-24 h-24',
    md: 'w-36 h-36',
    lg: 'w-48 h-48',
  };

  const textSizes = {
    sm: 'text-2xl',
    md: 'text-4xl',
    lg: 'text-5xl',
  };

  const tierSizes = {
    sm: 'text-xs',
    md: 'text-sm',
    lg: 'text-base',
  };

  const getColor = () => {
    if (score <= 30) return { stroke: '#22c55e', bg: 'bg-green-50', text: 'text-green-600' };
    if (score <= 55) return { stroke: '#eab308', bg: 'bg-yellow-50', text: 'text-yellow-600' };
    if (score <= 80) return { stroke: '#f97316', bg: 'bg-orange-50', text: 'text-orange-600' };
    return { stroke: '#ef4444', bg: 'bg-red-50', text: 'text-red-600' };
  };

  const colors = getColor();
  const circumference = 2 * Math.PI * 45;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className={`${sizeClasses[size]} relative`}>
      <svg className="w-full h-full transform -rotate-90">
        {/* Background circle */}
        <circle
          cx="50%"
          cy="50%"
          r="45%"
          fill="none"
          stroke="#e2e8f0"
          strokeWidth="8"
        />
        {/* Progress circle */}
        <circle
          cx="50%"
          cy="50%"
          r="45%"
          fill="none"
          stroke={colors.stroke}
          strokeWidth="8"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className="transition-all duration-1000 ease-out"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className={`${textSizes[size]} font-bold ${colors.text}`}>
          {Math.round(score)}
        </span>
        <span className={`${tierSizes[size]} font-semibold ${colors.text} uppercase tracking-wide`}>
          {riskTier}
        </span>
      </div>
    </div>
  );
}
