export const SEASIDE_COLORS = {
  ocean: '#26648E',        // Ocean Blue: Core brand, active navigation, headers
  sky: '#4F8FC0',          // Sky Blue: Secondary buttons, secondary charts
  turquoise: '#53D2DC',    // Sea Turquoise: Positive highlights, map selection
  sand: '#FFE3B3',         // Soft Sand: Warm alerts, telemetry tags
  sandLight: '#FFF9EE',
  pageBg: '#F7FAFC',       // Crisp coastal canvas
  cardBg: '#FFFFFF',       // Card background
  textPrimary: '#263746',  // Deep Slate Navy
  textSecondary: '#667789',// Muted Slate
  border: '#E3EAF0',       // Soft Coastal Border
  blueSubtle: '#EDF5FA',   // Very light blue tint
};

export const RISK_COLORS = {
  Low: '#10B981',        // Emerald green
  Moderate: '#F59E0B',   // Warm amber / gold
  High: '#F97316',       // Orange
  Critical: '#EF4444',   // Red
};

export const getRiskColor = (tier: string): string => {
  return RISK_COLORS[tier as keyof typeof RISK_COLORS] || '#26648E';
};

export const getRiskBadgeClass = (tier: string): string => {
  switch (tier?.toLowerCase()) {
    case 'critical':
      return 'bg-red-50 text-red-700 border-red-200';
    case 'high':
      return 'bg-orange-50 text-orange-700 border-orange-200';
    case 'moderate':
      return 'bg-amber-50 text-amber-700 border-amber-200';
    case 'low':
      return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    default:
      return 'bg-[#EDF5FA] text-[#26648E] border-[#E3EAF0]';
  }
};
