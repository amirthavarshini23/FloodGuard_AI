import React from 'react';
import { AlertCircle } from 'lucide-react';

interface EmptyStateProps {
  title: string;
  description: string;
  icon?: React.ReactNode;
  action?: {
    label: string;
    onClick: () => void;
  };
  actionText?: string;
  onAction?: () => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  title,
  description,
  icon,
  action,
  actionText,
  onAction,
}) => {
  const btnLabel = action?.label || actionText;
  const btnClick = action?.onClick || onAction;

  return (
    <div className="bg-white border border-dashed border-[#CBD5E1] rounded-xl p-8 text-center my-4">
      <div className="w-12 h-12 rounded-full bg-[#EDF5FA] text-[#26648E] flex items-center justify-center mx-auto mb-3">
        {icon || <AlertCircle className="w-6 h-6 text-[#26648E]" />}
      </div>
      <h3 className="text-base font-bold text-[#263746] mb-1">{title}</h3>
      <p className="text-sm text-[#667789] max-w-md mx-auto mb-4">{description}</p>
      {btnLabel && btnClick && (
        <button
          onClick={btnClick}
          className="inline-flex items-center px-4 py-2 text-sm font-semibold text-white bg-[#26648E] hover:bg-[#1E4F70] rounded-lg shadow-sm transition-all"
        >
          {btnLabel}
        </button>
      )}
    </div>
  );
};

export default EmptyState;
