'use client';

import React, { useRef, useMemo } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { Sphere } from '@react-three/drei';
import * as THREE from 'three';

interface JarvisSphereProps {
  className?: string;
  status?: 'idle' | 'thinking' | 'speaking';
}

function AnimatedSphere({ status = 'idle' }: { status: JarvisSphereProps['status'] }) {
  const meshRef = useRef<THREE.Mesh>(null);
  const materialRef = useRef<THREE.ShaderMaterial>(null);

  // Shader material for animated sphere
  const shaderMaterial = useMemo(() => {
    return new THREE.ShaderMaterial({
      uniforms: {
        time: { value: 0 },
        status: { value: 0 }, // 0=idle, 1=thinking, 2=speaking
        color1: { value: new THREE.Color('#0891B2') }, // primary
        color2: { value: new THREE.Color('#22D3EE') }, // secondary
      },
      vertexShader: `
        varying vec2 vUv;
        varying vec3 vPosition;
        uniform float time;

        void main() {
          vUv = uv;
          vPosition = position;

          // Subtle wave distortion
          vec3 pos = position;
          float wave = sin(position.y * 3.0 + time) * 0.05;
          pos += normal * wave;

          gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
        }
      `,
      fragmentShader: `
        uniform float time;
        uniform float status;
        uniform vec3 color1;
        uniform vec3 color2;
        varying vec2 vUv;
        varying vec3 vPosition;

        void main() {
          // Animated gradient based on position and time
          float pattern = sin(vPosition.x * 2.0 + time) *
                         cos(vPosition.y * 2.0 + time) *
                         sin(vPosition.z * 2.0 + time);

          // Mix colors based on pattern
          vec3 color = mix(color1, color2, pattern * 0.5 + 0.5);

          // Pulse effect when thinking/speaking
          float pulse = 1.0 + sin(time * 3.0) * 0.2 * status;
          color *= pulse;

          // Fresnel effect for glassmorphism
          vec3 viewDirection = normalize(cameraPosition - vPosition);
          float fresnel = pow(1.0 - abs(dot(viewDirection, normalize(vPosition))), 2.0);
          color += fresnel * 0.3;

          gl_FragColor = vec4(color, 0.8);
        }
      `,
      transparent: true,
      side: THREE.DoubleSide,
    });
  }, []);

  useFrame((state) => {
    if (meshRef.current) {
      // Rotate sphere
      meshRef.current.rotation.y += 0.005;
      meshRef.current.rotation.x += 0.002;
    }

    if (materialRef.current) {
      // Update time uniform
      materialRef.current.uniforms.time.value = state.clock.elapsedTime;

      // Update status uniform
      const statusValue = status === 'idle' ? 0 : status === 'thinking' ? 1 : 2;
      materialRef.current.uniforms.status.value = statusValue;
    }
  });

  return (
    <Sphere ref={meshRef} args={[1, 64, 64]}>
      <primitive object={shaderMaterial} ref={materialRef} attach="material" />
    </Sphere>
  );
}

export function JarvisSphere({ className, status = 'idle' }: JarvisSphereProps) {
  return (
    <div className={className} style={{ width: '100%', height: '100%' }}>
      <Canvas camera={{ position: [0, 0, 3], fov: 50 }}>
        <ambientLight intensity={0.5} />
        <pointLight position={[10, 10, 10]} intensity={1} />
        <AnimatedSphere status={status} />
      </Canvas>
    </div>
  );
}
