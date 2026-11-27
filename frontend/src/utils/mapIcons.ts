import L from 'leaflet';
import { SEASIDE_COLORS, getRiskColor } from './colors';

// Fix for default Leaflet marker icons in Vite/bundler environments
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

// Custom styled div icons for Flood Stations
export const createStationIcon = (tier: string, isFlooded: boolean) => {
  const color = isFlooded ? '#EF4444' : getRiskColor(tier);
  const pulseHtml = isFlooded
    ? `<span class="absolute -top-1 -right-1 flex h-3 w-3">
        <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
        <span class="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
      </span>`
    : '';

  return L.divIcon({
    className: 'custom-station-marker',
    html: `
      <div class="relative flex items-center justify-center w-7 h-7 rounded-full shadow-md transition-transform hover:scale-125" style="background-color: ${color}; border: 2px solid #ffffff;">
        <svg class="w-3.5 h-3.5 text-white" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>
        </svg>
        ${pulseHtml}
      </div>
    `,
    iconSize: [28, 28],
    iconAnchor: [14, 14],
    popupAnchor: [0, -14],
  });
};

// Route Network node icons
export const createNodeIcon = (type: 'origin' | 'shelter' | 'junction', isSelected = false) => {
  let bgColor = SEASIDE_COLORS.sky;
  let iconSvg = '';
  let size = 26;

  if (type === 'origin') {
    bgColor = SEASIDE_COLORS.ocean;
    size = 32;
    iconSvg = `
      <svg class="w-4 h-4 text-white" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
        <circle cx="12" cy="12" r="10"/>
        <polyline points="12 6 12 12 16 14"/>
      </svg>`;
  } else if (type === 'shelter') {
    bgColor = '#10B981'; // Emerald shelter
    size = 32;
    iconSvg = `
      <svg class="w-4 h-4 text-white" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
        <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
      </svg>`;
  } else {
    bgColor = '#64748B'; // Junction
    size = 20;
    iconSvg = `<span class="w-2 h-2 rounded-full bg-white"></span>`;
  }

  const border = isSelected ? `3px solid #FFE3B3` : `2px solid #ffffff`;
  const ring = isSelected ? `box-shadow: 0 0 0 4px ${SEASIDE_COLORS.ocean};` : `box-shadow: 0 2px 8px rgba(0,0,0,0.2);`;

  return L.divIcon({
    className: 'custom-node-marker',
    html: `
      <div class="flex items-center justify-center rounded-full transition-transform hover:scale-110" 
           style="width: ${size}px; height: ${size}px; background-color: ${bgColor}; border: ${border}; ${ring}">
        ${iconSvg}
      </div>
    `,
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
    popupAnchor: [0, -size / 2],
  });
};
