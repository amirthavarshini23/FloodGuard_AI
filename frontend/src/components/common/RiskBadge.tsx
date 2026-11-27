import React from 'react';
import { getRiskBadgeClass } from '../../utils/colors';

interface RiskBadgeProps {
  tier: string;
  size?: 'sm' | 'md' | 'lg';
  showDot?: boolean;
}

export const RiskBadge: React.FC<RiskBadgeProps> = ({ tier, size = 'md', showDot = true }) => {
  const badgeClass = getRiskBadgeClass(tier);

  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-xs px-2.5 py-1',
    lg: 'text-sm px-3.5 py-1.5 font-bold',
  };

  const dotColors: Record<string, string> = {
    critical: 'bg-red-500',
    high: 'bg-orange-500',
    moderate: 'bg-amber-500',
    low: 'bg-emerald-500',
  };

  const dotColor = dotColors[tier?.toLowerCase()] || 'bg-[#26648E]';

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full font-semibold border ${badgeClass} ${sizeClasses[size]}`}
    >
      {showDot && <span className={`w-1.5 h-1.5 rounded-full ${dotColor}`} />}
      {tier} Risk
    </span>
  );
};

export default RiskBadge;
