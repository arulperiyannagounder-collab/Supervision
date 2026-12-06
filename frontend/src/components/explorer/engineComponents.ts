import type { ComponentType } from '../../types/api';

export interface EngineComponentInfo {
  id: ComponentType;
  name: string;
  subsystem: string;
  position: [number, number, number];
  size: [number, number, number];
  description: string;
  inspectionFocus: string;
  svgRect: { x: number; y: number; w: number; h: number };
}

export const ENGINE_COMPONENTS: EngineComponentInfo[] = [
  {
    id: 'engine_block',
    name: 'Engine Block & Valve Cover',
    subsystem: 'Core Powertrain',
    position: [0, 0.2, 0],
    size: [2.2, 1.1, 1.5],
    description:
      'Cast-aluminum cylinder block and upper valve cover assembly housing combustion chambers and valvetrain.',
    inspectionFocus: 'Check for oil seepage, gasket residue, or surface cracks.',
    svgRect: { x: 210, y: 130, w: 220, h: 140 },
  },
  {
    id: 'cap',
    name: 'Oil / Coolant Filler Cap',
    subsystem: 'Fluid Sealing',
    position: [0.55, 0.85, 0.25],
    size: [0.34, 0.18, 0.34],
    description: 'Threaded pressure-retaining filler cap on the upper valve cover.',
    inspectionFocus: 'Verify cap presence, proper seating, and intact seal.',
    svgRect: { x: 365, y: 145, w: 42, h: 42 },
  },
  {
    id: 'bolt',
    name: 'Mounting Bolt',
    subsystem: 'Structural Fasteners',
    position: [-0.75, 0.8, 0.48],
    size: [0.16, 0.14, 0.16],
    description: 'Hex-head torque fastener securing the valve cover and accessory bracket.',
    inspectionFocus: 'Confirm fastener presence and flush seating.',
    svgRect: { x: 225, y: 145, w: 24, h: 24 },
  },
  {
    id: 'belt',
    name: 'Serpentine Drive Belt',
    subsystem: 'Accessory Drive',
    position: [-1.35, 0.15, 0],
    size: [0.22, 1.05, 1.1],
    description: 'Multi-ribbed rubber belt transferring crankshaft torque to alternator and water pump.',
    inspectionFocus: 'Inspect ribs for fraying, glazing, or transverse cracks.',
    svgRect: { x: 145, y: 140, w: 45, h: 120 },
  },
  {
    id: 'hose',
    name: 'Coolant Hose',
    subsystem: 'Thermal Management',
    position: [1.35, 0.35, 0.45],
    size: [0.95, 0.24, 0.24],
    description: 'Reinforced EPDM coolant routing hose connecting radiator outlet to thermostat housing.',
    inspectionFocus: 'Check for displacement, swelling, chafing, or surface splits.',
    svgRect: { x: 445, y: 165, w: 120, h: 32 },
  },
  {
    id: 'clamp',
    name: 'Hose Clamp',
    subsystem: 'Thermal Management',
    position: [0.98, 0.35, 0.45],
    size: [0.14, 0.3, 0.3],
    description: 'Spring-tension band clamp securing the coolant hose onto the engine flange.',
    inspectionFocus: 'Confirm clamp presence and alignment over the hose barb.',
    svgRect: { x: 432, y: 160, w: 18, h: 42 },
  },
  {
    id: 'battery',
    name: '12V Starter Battery',
    subsystem: 'Electrical Storage',
    position: [1.9, 0.1, -0.85],
    size: [1.0, 0.85, 0.75],
    description: '12-volt automotive starter battery supplying cranking current and ECU power.',
    inspectionFocus: 'Verify casing integrity and secure hold-down bracket.',
    svgRect: { x: 470, y: 60, w: 110, h: 80 },
  },
  {
    id: 'battery_terminal',
    name: 'Battery Terminal',
    subsystem: 'Electrical Storage',
    position: [1.65, 0.62, -0.7],
    size: [0.24, 0.22, 0.24],
    description: 'Lead-alloy positive/negative post clamp connecting main starter harness.',
    inspectionFocus: 'Check for sulfation, green/white corrosion buildup, or loose clamp.',
    svgRect: { x: 482, y: 72, w: 28, h: 24 },
  },
  {
    id: 'connector',
    name: 'Electrical Connector',
    subsystem: 'Harness & Sensors',
    position: [-0.2, 0.45, 0.95],
    size: [0.42, 0.26, 0.34],
    description: 'Multi-pin weatherproof sensor harness plug seated into the intake manifold.',
    inspectionFocus: 'Verify full latching, pin alignment, and absence of displacement.',
    svgRect: { x: 280, y: 285, w: 68, h: 34 },
  },
];
