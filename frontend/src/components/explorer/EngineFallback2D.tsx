import type { ComponentType } from '../../types/api';
import { ENGINE_COMPONENTS } from './engineComponents';

interface EngineFallback2DProps {
  selectedId: ComponentType;
  flaggedId: ComponentType | null;
  onSelect: (id: ComponentType) => void;
}

export function EngineFallback2D({
  selectedId,
  flaggedId,
  onSelect,
}: EngineFallback2DProps) {
  return (
    <div className="flex h-full w-full items-center justify-center bg-app p-4">
      <svg
        viewBox="0 0 640 360"
        className="h-full w-full max-h-[420px] rounded border border-line bg-header"
        role="img"
        aria-label="2D Technical Engine Bay Schematic"
      >
        <defs>
          <pattern id="tech-grid" width="24" height="24" patternUnits="userSpaceOnUse">
            <path
              d="M 24 0 L 0 0 0 24"
              fill="none"
              stroke="rgba(148,163,184,0.08)"
              strokeWidth="1"
            />
          </pattern>
        </defs>
        <rect width="640" height="360" fill="url(#tech-grid)" />
        <text
          x="16"
          y="24"
          fill="#64748b"
          fontSize="11"
          fontFamily="JetBrains Mono, monospace"
        >
          2D TECHNICAL SCHEMATIC · ENGINE BAY TOP-DOWN
        </text>

        {ENGINE_COMPONENTS.map((comp) => {
          const isFlagged = flaggedId === comp.id;
          const isSelected = selectedId === comp.id;
          const stroke = isFlagged ? '#f59e0b' : isSelected ? '#22d3ee' : '#334155';
          const fill = isFlagged
            ? 'rgba(245, 158, 11, 0.2)'
            : isSelected
              ? 'rgba(6, 182, 212, 0.2)'
              : 'rgba(30, 41, 59, 0.65)';

          return (
            <g
              key={comp.id}
              onClick={() => onSelect(comp.id)}
              className="cursor-pointer"
            >
              <rect
                x={comp.svgRect.x}
                y={comp.svgRect.y}
                width={comp.svgRect.w}
                height={comp.svgRect.h}
                rx={4}
                fill={fill}
                stroke={stroke}
                strokeWidth={isSelected || isFlagged ? 2.5 : 1.5}
              />
              <text
                x={comp.svgRect.x + comp.svgRect.w / 2}
                y={comp.svgRect.y + comp.svgRect.h / 2 + 4}
                textAnchor="middle"
                fill={isFlagged ? '#fcd34d' : isSelected ? '#a5f3fc' : '#cbd5e1'}
                fontSize="10"
                fontFamily="JetBrains Mono, monospace"
              >
                {comp.id}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
