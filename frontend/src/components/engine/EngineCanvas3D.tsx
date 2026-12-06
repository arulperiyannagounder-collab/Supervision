import { useEffect, useRef, useSyncExternalStore } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib';

export type ComponentStateStatus = 'normal' | 'flagged' | 'unknown';

export interface EnginePart3D {
  id: string;
  label: string;
  type: string;
  position: [number, number, number];
  size: [number, number, number];
  baseColor: string;
  status: ComponentStateStatus;
  description: string;
}

interface EngineCanvas3DProps {
  parts: EnginePart3D[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  resetSignal: number;
}

function subscribeToTheme(onChange: () => void) {
  const observer = new MutationObserver(onChange);
  observer.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  return () => observer.disconnect();
}

function getThemeSnapshot() {
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light';
}

function getPartColor(part: EnginePart3D, isSelected: boolean, theme: string): string {
  if (isSelected) return theme === 'dark' ? '#e6a33f' : '#00a980';
  if (part.status === 'flagged') return '#f59e0b';
  if (part.status === 'unknown') return '#64748b';
  return part.baseColor;
}

export default function EngineCanvas3D({
  parts,
  selectedId,
  onSelect,
  resetSignal,
}: EngineCanvas3DProps) {
  const controlsRef = useRef<OrbitControlsImpl | null>(null);
  const theme = useSyncExternalStore(subscribeToTheme, getThemeSnapshot, () => 'light');

  useEffect(() => {
    if (resetSignal > 0 && controlsRef.current) {
      controlsRef.current.reset();
    }
  }, [resetSignal]);

  return (
    <Canvas
      camera={{ position: [4.2, 3.2, 4.6], fov: 45 }}
      className="h-full w-full rounded-lg bg-app"
    >
      <ambientLight intensity={0.65} />
      <directionalLight position={[5, 8, 5]} intensity={1.1} />
      <directionalLight position={[-4, 4, -4]} intensity={0.4} color={theme === 'dark' ? '#d18a2c' : '#00bd91'} />

      {/* Engine Bay Base Frame */}
      <mesh position={[0, -0.55, 0]} receiveShadow>
        <boxGeometry args={[6.2, 0.14, 4.4]} />
        <meshStandardMaterial color="#181d26" metalness={0.5} roughness={0.6} />
      </mesh>
      <gridHelper args={[6.2, 16, '#263042', '#171c26']} position={[0, -0.47, 0]} />

      {parts.map((part) => {
        const isSelected = selectedId === part.id;
        const color = getPartColor(part, isSelected, theme);
        return (
          <group key={part.id} position={part.position}>
            <mesh
              onClick={(e) => {
                e.stopPropagation();
                onSelect(part.id);
              }}
            >
              <boxGeometry args={part.size} />
              <meshStandardMaterial
                color={color}
                metalness={0.45}
                roughness={0.45}
                emissive={isSelected ? '#0891b2' : part.status === 'flagged' ? '#78350f' : '#000000'}
                emissiveIntensity={isSelected ? 0.45 : part.status === 'flagged' ? 0.35 : 0}
              />
            </mesh>
          </group>
        );
      })}

      <OrbitControls
        ref={controlsRef}
        enablePan
        enableZoom
        minDistance={2.5}
        maxDistance={10}
      />
    </Canvas>
  );
}
