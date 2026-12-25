// The moving answer sheet behind the home page title (react-three-fiber).
import React, { useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import * as THREE from "three";

const ROWS = 17, GROUPS = 9, STEP = 0.95, GAP = 0.8;        // 4 bubbles, then a gap, like a real OMR sheet
const PENS = ["#0a84ff", "#5e5ce6", "#ff9f0a", "#ff375f"].map((c) => new THREE.Color(c));
const LOOKS = { light: { ring: new THREE.Color("#c3c6d2"), fog: "#f5f5f7" }, dark: { ring: new THREE.Color("#4a4a52"), fog: "#000000" } };
const look = () => LOOKS[document.documentElement.dataset.theme] || LOOKS.light;

const spots = [];
for (let row = 0; row < ROWS; row++)
  for (let group = 0; group < GROUPS; group++) {
    const answer = (row * 7 + group * 5 + ((row * group) % 3)) % 4;
    for (let i = 0; i < 4; i++)
      spots.push({ x: (group * 4 + i - (GROUPS * 4 - 1) / 2) * STEP + (group - (GROUPS - 1) / 2) * GAP,
        y: ((ROWS - 1) / 2 - row) * 1.05, pen: PENS[(row + group) % 4], chosen: i === answer, start: row * 0.32 + group * 0.12, fill: 0 });
  }

function Sheet({ still, ring }) {
  const rings = useRef(), pellets = useRef();
  const { camera } = useThree();
  const pen = useRef({ ndc: new THREE.Vector2(9, 9), at: new THREE.Vector3(99, 99, 0) });
  const tools = useMemo(() => ({ o: new THREE.Object3D(), c: new THREE.Color(), ray: new THREE.Raycaster(),
    plane: new THREE.Plane(new THREE.Vector3(0, 0, 1), 0), hit: new THREE.Vector3() }), []);

  useEffect(() => {
    // The form lies on top of the canvas, so listen on the whole window.
    const move = (e) => pen.current.ndc.set((e.clientX / innerWidth) * 2 - 1,
      1 - ((e.clientY + scrollY) / document.getElementById("hero-3d").clientHeight) * 2);
    addEventListener("pointermove", move, { passive: true });
    return () => removeEventListener("pointermove", move);
  }, []);

  useFrame(({ clock }, delta) => {
    const { o, c, ray, plane, hit } = tools, t = still ? 5 : clock.elapsedTime;
    ray.setFromCamera(pen.current.ndc, camera);
    if (ray.ray.intersectPlane(plane, hit)) pen.current.at.lerp(hit, 0.15);
    const speed = still ? 1 : 1 - Math.exp(-delta * 7);
    spots.forEach((s, i) => {
      const near = Math.exp(-((s.x - pen.current.at.x) ** 2 + (s.y - pen.current.at.y) ** 2) / 3.2);
      const beat = (t - s.start + 14) % 14;                  // marked for 9 seconds, then rubbed out
      s.fill += (Math.max(s.chosen && beat < 9 ? 1 : 0, near) - s.fill) * speed;
      const z = Math.sin(s.x * 0.35 + t * 0.7) * 0.22 + Math.cos(s.y * 0.5 + t * 0.5) * 0.18 + near * 0.9;
      o.position.set(s.x, s.y, z);
      o.rotation.set(0, 0, 0);
      o.scale.setScalar(1);
      o.updateMatrix();
      rings.current.setMatrixAt(i, o.matrix);
      rings.current.setColorAt(i, c.copy(ring).lerp(s.pen, s.fill * 0.8));
      o.rotation.x = Math.PI / 2;
      o.scale.setScalar(Math.max(0.001, s.fill));
      o.updateMatrix();
      pellets.current.setMatrixAt(i, o.matrix);
      pellets.current.setColorAt(i, c.copy(s.pen));
    });
    for (const mesh of [rings.current, pellets.current]) {
      mesh.instanceMatrix.needsUpdate = true;
      mesh.instanceColor.needsUpdate = true;
    }
  });

  return (<>
    <instancedMesh ref={rings} args={[null, null, spots.length]} frustumCulled={false}>
      <torusGeometry args={[0.33, 0.035, 8, 28]} /><meshStandardMaterial roughness={0.5} />
    </instancedMesh>
    <instancedMesh ref={pellets} args={[null, null, spots.length]} frustumCulled={false}>
      <cylinderGeometry args={[0.24, 0.27, 0.18, 24]} /><meshStandardMaterial roughness={0.35} />
    </instancedMesh>
  </>);
}

function Hero() {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const [seen, setSeen] = useState(true);
  const [colours, setColours] = useState(look);
  useEffect(() => {
    const change = () => setColours(look());
    document.addEventListener("themechange", change);
    return () => document.removeEventListener("themechange", change);
  }, []);
  useEffect(() => {                                           // stop drawing when scrolled away
    const watcher = new IntersectionObserver(([entry]) => setSeen(entry.isIntersecting));
    watcher.observe(document.getElementById("hero-3d"));
    return () => watcher.disconnect();
  }, []);
  return (
    <Canvas dpr={[1, 1.5]} frameloop={still ? "demand" : seen ? "always" : "never"}
      camera={{ position: [0, -10.5, 7.5], fov: 50 }} onCreated={({ camera }) => camera.lookAt(0, 0.5, 0)}
      gl={{ alpha: true, antialias: true, powerPreference: "low-power" }}>
      <fog attach="fog" key={colours.fog} args={[colours.fog, 9, 22]} />
      <ambientLight intensity={2} />
      <directionalLight position={[-6, 4, 9]} intensity={2.4} />
      <Sheet still={still} ring={colours.ring} />
    </Canvas>
  );
}

// Without WebGL the page keeps its plain green background.
const box = document.getElementById("hero-3d");
const test = document.createElement("canvas");
if (box && test.getContext("webgl2")) createRoot(box).render(<Hero />);
