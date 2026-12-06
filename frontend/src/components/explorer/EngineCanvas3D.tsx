import { useEffect, useRef } from 'react';
import { Canvas } from '@react-three/fiber';
import { Html, OrbitControls } from '@react-three/drei';
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib';
import type { ComponentType } from '../../types/api';
import { ENGINE_COMPONENTS, type EngineComponentInfo } from './engineComponents';

interface EngineCanvas3DProps {
  selectedId: ComponentType;
  flaggedId: ComponentType | null;
  onSelect: (id: ComponentType) => void;
  resetSignal: number;
}

function ComponentMesh({
  comp,
  isSelected,
  isFlagged,
  onSelect,
}: {
  comp: EngineComponentInfo;
  isSelected: boolean;
  isFlagged: boolean;
  onSelect: (id: ComponentType) => void;
}) {
  const baseColor = isFlagged
    ? '#f59e0b'
    : isSelected
      ? '#06b6d4'
      : comp.id === 'engine_block'
        ? '#2c3442'
        : comp.id === 'battery'
          ? '#1e2430'
          : '#475569';

  const emissiveColor = isFlagged ? '#b45309' : isSelected ? '#0891b2' : '#000000';
  const emissiveIntensity = isFlagged ? 0.55 : isSelected ? 0.45 : 0;

  return (
    <group position={comp.position}>
      <mesh
        onClick={(e) => {
          e.stopPropagation();
          onSelect(comp.id);
        }}
        castShadow
        receiveShadow
      >
        {comp.id === 'cap' || comp.id === 'bolt' || comp.id === 'clamp' ? (
          <cylinderGeometry
            args={[comp.size[0] * 0.5, comp.size[0] * 0.5, comp.size[1], 24]}
          />
        ) : comp.id === 'hose' ? (
          <cylinderGeometry
            args={[comp.size[1] * 0.5, comp.size[1] * 0.5, comp.size[0], 20]}
          />
        ) : (
          <boxGeometry args={comp.size} />
        )}
        <meshStandardMaterial
          color={baseColor}
          emissive={emissiveColor}
          emissiveIntensity={emissiveIntensity}
          metalness={0.55}
          roughness={0.35}
        />
      </mesh>

      {/* Interactive Marker */}
      <Html
        position={[0, comp.size[1] * 0.5 + 0.18, 0]}
        center
        distanceFactor={7}
        zIndexRange={[10, 0]}
      >
        <button
          type="button"
          onClick={() => onSelect(comp.id)}
          className={`rounded border px-1.5 py-0.5 font-mono text-[10px] whitespace-nowrap transition-colors ${
            isFlagged
              ? 'border-amber-400 bg-amber-500/90 text-slate-950 font-semibold'
              : isSelected
                ? 'border-cyan-400 bg-cyan-500/90 text-slate-950 font-semibold'
                : 'border-slate-700 bg-sidebar/90 text-slate-200 hover:border-cyan-400'
          }`}
        >
          {isFlagged ? `FAULT: ${comp.name}` : comp.name}
        </button>
      </Html>
    </group>
  );
}

export default function EngineCanvas3D({
  selectedId,
  flaggedId,
  onSelect,
  resetSignal,
}: EngineCanvas3DProps) {
  const controlsRef = useRef<OrbitControlsImpl | null>(null);

  useEffect(() => {
    if (controlsRef.current) {
      controlsRef.current.reset();
    }
  }, [resetSignal]);

  return (
    <Canvas
      camera={{ position: [4.2, 3.0, 4.4], fov: 42 }}
      className="h-full w-full"
      dpr={[1, 2]}
    >
      <color attach="background" args={['#090b0f']} />
      <ambientLight intensity={0.6} />
      <directionalLight position={[5, 8, 5]} intensity={1.2} color="#f8fafc" />
      <directionalLight position={[-5, 3, -4]} intensity={0.5} color="#38bdf8" />

      {/* Engine Bay Base Frame */}
      <mesh position={[0, -0.42, 0]} receiveShadow>
        <boxGeometry args={[5.4, 0.12, 3.6]} />
        <meshStandardMaterial color="#131720" metalness={0.4} roughness={0.7} />
      </mesh>
      <gridHelper args={[6, 16, '#1e293b', '#131924']} position={[0, -0.35, 0]} />

      {ENGINE_COMPONENTS.map((comp) => (
        <ComponentMesh
          key={comp.id}
          comp={comp}
          isSelected={selectedId === comp.id}
          isFlagged={flaggedId === comp.id}
          onSelect={onSelect}
        />
      ))}

      <OrbitControls
        ref={controlsRef}
        enableDamping
        dampingFactor={0.08}
        minDistance={2.5}
        maxDistance={9}
        maxPolarAngle={Math.PI / 2 - 0.05}
      />
    </Canvas>
  );
}
