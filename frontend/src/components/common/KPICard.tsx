import React from 'react';

interface KPICardProps {
  title: string;
  value: string | number;
  subtitle: string;
  icon: React.ReactNode;
  accentColor?: string;
  badgeText?: string;
  iconBg?: string;
}

export const KPICard: React.FC<KPICardProps> = ({
  title,
  value,
  subtitle,
  icon,
  accentColor = '#26648E',
  badgeText,
  iconBg = '#EDF5FA',
}) => {
  return (
    <div
      className="bg-white rounded-xl border border-[#E3EAF0] p-5 shadow-sm transition-all duration-200 hover:shadow-md hover:-translate-y-0.5 flex flex-col justify-between"
      style={{ borderTop: `4px solid ${accentColor}` }}
    >
      <div>
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2.5">
            <div
              className="w-8 h-8 rounded-lg flex items-center justify-center text-sm font-semibold"
              style={{ backgroundColor: iconBg }}
            >
              {icon}
            </div>
            <span className="text-xs font-bold uppercase tracking-wider text-[#667789]">
              {title}
            </span>
          </div>
          {badgeText && (
            <span className="text-[11px] font-bold bg-[#FFF9EE] text-[#92400E] border border-[#FFE3B3] px-2 py-0.5 rounded-full">
              {badgeText}
            </span>
          )}
        </div>
        <div className="text-2xl lg:text-3xl font-extrabold text-[#263746] tracking-tight">
          {value}
        </div>
      </div>
      <div className="mt-3 pt-2.5 border-t border-[#F1F5F9] text-xs font-medium text-[#667789] flex items-center gap-1.5">
        {subtitle}
      </div>
    </div>
  );
};

export default KPICard;
