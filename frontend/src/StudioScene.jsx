import React, { useEffect, useRef } from "react";
import { gsap } from "gsap";
import { useGSAP } from "@gsap/react";
import {
  AmbientLight,
  Color,
  DirectionalLight,
  Group,
  Mesh,
  MeshStandardMaterial,
  OrthographicCamera,
  Scene,
  TorusKnotGeometry,
  Vector3,
  WebGLRenderer,
} from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

gsap.registerPlugin(useGSAP);

export function usePageMotion(page, editing) {
  const ref = useRef(null);
  useGSAP(
    () => {
      const media = gsap.matchMedia();
      media.add("(prefers-reduced-motion: no-preference)", () => {
        const panels = ref.current.querySelectorAll(
          ".panel, .instrument, .profile-summary",
        );
        if (panels.length)
          gsap.from(panels, {
            y: 7,
            duration: 0.34,
            stagger: 0.035,
            ease: "power2.out",
            clearProps: "transform",
          });
      });
      return () => media.revert();
    },
    { scope: ref, dependencies: [page, editing], revertOnUpdate: true },
  );
  return ref;
}

// Flute a continuous tube around its own centreline so the ribs follow the knot.
function flutedKnot() {
  const rings = 540,
    sides = 24;
  const tube = new TorusKnotGeometry(0.89, 0.26, rings, sides, 2, 3);
  const positions = tube.attributes.position;
  const center = new Vector3(),
    vertex = new Vector3();
  for (let i = 0; i <= rings; i++) {
    const first = i * (sides + 1);
    center.set(0, 0, 0);
    for (let j = 0; j < sides; j++)
      center.add(vertex.fromBufferAttribute(positions, first + j));
    center.divideScalar(sides);
    const radius = 0.96 + 0.075 * Math.cos((2 * Math.PI * i) / 6);
    for (let j = 0; j <= sides; j++) {
      vertex
        .fromBufferAttribute(positions, first + j)
        .sub(center)
        .multiplyScalar(radius)
        .add(center);
      positions.setXYZ(first + j, vertex.x, vertex.y, vertex.z);
    }
  }
  tube.computeVertexNormals();
  return tube;
}

function sculpture(variant) {
  const group = new Group();
  const finish = (color) =>
    new MeshStandardMaterial({ color, metalness: 0.29, roughness: 0.33 });
  if (variant === "mouse") {
    group.add(new Mesh(flutedKnot(), finish(0xc8ee83)));
    group.rotation.set(-0.34, 0.35, -0.42);
  } else if (variant === "keyboard") {
    const key = new RoundedBoxGeometry(0.78, 0.68, 0.48, 3, 0.11);
    const lime = finish(0xc9ef82),
      pearl = finish(0xe0dfce);
    for (let i = 0; i < 9; i++) {
      const cap = new Mesh(key, i % 4 === 0 ? lime : pearl);
      cap.position.set(
        ((i % 3) - 1) * 0.87,
        (1 - Math.floor(i / 3)) * 0.78,
        i === 4 ? 0.27 : 0,
      );
      group.add(cap);
    }
    group.rotation.set(0.56, -0.48, -0.32);
  } else {
    const tile = new RoundedBoxGeometry(2.22, 1.58, 0.19, 3, 0.09);
    const colors = [0x67716b, 0x9ca5a0, 0xe8e5d4, 0xcaed86];
    colors.forEach((color, i) => {
      const plate = new Mesh(tile, finish(color));
      plate.position.set(i * 0.12 - 0.18, i * 0.055 - 0.08, i * 0.3 - 0.45);
      plate.rotation.z = i * 0.085;
      group.add(plate);
    });
    group.rotation.set(-0.55, 0.65, -0.42);
  }
  return group;
}

export function StudioScene({ variant }) {
  const host = useRef(null),
    controller = useRef(null);
  useEffect(() => {
    const node = host.current;
    let renderer;
    try {
      renderer = new WebGLRenderer({
        alpha: true,
        antialias: true,
        powerPreference: "low-power",
      });
    } catch {
      return;
    }
    node.append(renderer.domElement);
    const scene = new Scene(),
      stage = new Group();
    scene.add(stage, new AmbientLight(0xffffff, 1.0));
    for (const [x, y, z, color, power] of [
      [-3, 4, 4, 0xfff7de, 3.1],
      [3, 1, -2, 0xedffdb, 3.5],
      [2, -3, 1, 0xb4c3cf, 0.6],
    ]) {
      const light = new DirectionalLight(new Color(color), power);
      light.position.set(x, y, z);
      scene.add(light);
    }
    const camera = new OrthographicCamera(-2, 2, 1.68, -1.68, 0.1, 25);
    camera.position.z = 8;
    const models = new Map();
    const motion = matchMedia("(prefers-reduced-motion: reduce)");
    const draw = () => {
      if (document.hidden || renderer.getContext().isContextLost()) return;
      renderer.render(scene, camera);
      node.dataset.rendered = "true";
    };
    const resize = () => {
      const { clientWidth: w, clientHeight: h } = node;
      if (!w || !h) return;
      renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
      renderer.setSize(w, h, false);
      const half = Math.max(1.58, (1.65 * h) / w);
      camera.top = half;
      camera.bottom = -half;
      camera.right = (half * w) / h;
      camera.left = -camera.right;
      camera.updateProjectionMatrix();
      draw();
    };
    const turn = { angle: 0 };
    let variantKey,
      inView = false,
      lastFrame = 0;
    function pose() {
      const a = turn.angle;
      stage.position.y = 0.1 * Math.sin(a);
      stage.rotation.set(
        0.16 * Math.sin(a),
        variantKey === "mouse" ? a : 0.7 * Math.sin(a),
        0.09 * Math.sin(2 * a),
      );
    }
    const orbit = gsap.to(turn, {
      angle: 2 * Math.PI,
      duration: 10,
      repeat: -1,
      ease: "none",
      paused: true,
      onUpdate: () => {
        const now = performance.now();
        if (now - lastFrame < 1000 / 30) return;
        lastFrame = now;
        pose();
        draw();
      },
    });
    const syncMotion = () => {
      if (motion.matches) {
        orbit.pause(0);
        pose();
        draw();
      } else {
        orbit.paused(
          !variantKey ||
            !inView ||
            document.hidden ||
            renderer.getContext().isContextLost(),
        );
      }
    };
    controller.current = (key) => {
      if (!models.has(key)) models.set(key, sculpture(key));
      stage.clear();
      stage.add(models.get(key));
      variantKey = key;
      orbit.pause(0);
      pose();
      draw();
      syncMotion();
    };
    const visibility = new IntersectionObserver(([entry]) => {
      inView = entry.isIntersecting;
      syncMotion();
    });
    visibility.observe(node);
    const observer = new ResizeObserver(resize);
    observer.observe(node);
    const lost = () => {
      delete node.dataset.rendered;
      syncMotion();
    };
    const restored = () => {
      resize();
      syncMotion();
    };
    const canvas = renderer.domElement;
    canvas.addEventListener("webglcontextlost", lost);
    canvas.addEventListener("webglcontextrestored", restored);
    document.addEventListener("visibilitychange", syncMotion);
    motion.addEventListener("change", syncMotion);
    resize();
    return () => {
      controller.current = null;
      orbit.kill();
      visibility.disconnect();
      observer.disconnect();
      motion.removeEventListener("change", syncMotion);
      document.removeEventListener("visibilitychange", syncMotion);
      canvas.removeEventListener("webglcontextlost", lost);
      canvas.removeEventListener("webglcontextrestored", restored);
      const resources = new Set();
      models.forEach((model) =>
        model.traverse((obj) => {
          if (obj.isMesh) {
            resources.add(obj.geometry);
            resources.add(obj.material);
          }
        }),
      );
      resources.forEach((resource) => resource.dispose());
      renderer.dispose();
      renderer.forceContextLoss();
      canvas.remove();
      delete node.dataset.rendered;
    };
  }, []);
  useEffect(() => {
    controller.current?.(variant);
  }, [variant]);
  return (
    <div ref={host} className="studio-scene" aria-hidden="true">
      <div className="scene-fallback">
        <i />
        <i />
        <i />
      </div>
    </div>
  );
}
