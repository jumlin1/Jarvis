'use client';

import { useEffect, useState } from 'react';
import { Cpu, HardDrive } from 'lucide-react';

interface SystemStats {
  cpu: number;
  memory: number;
  timestamp: string;
}

export function SystemStatus() {
  const [stats, setStats] = useState<SystemStats>({ cpu: 0, memory: 0, timestamp: '' });

  useEffect(() => {
    // Mock system stats for now (will be replaced with real WebSocket data)
    const interval = setInterval(() => {
      setStats({
        cpu: Math.random() * 100,
        memory: Math.random() * 100,
        timestamp: new Date().toISOString(),
      });
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="glass rounded-lg p-4 space-y-3">
      <h3 className="text-sm font-semibold text-text/70 mb-3">Система</h3>

      {/* CPU */}
      <div className="space-y-1">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-2">
            <Cpu size={16} className="text-primary" />
            <span className="text-text/80">CPU</span>
          </div>
          <span className="text-text font-medium">{stats.cpu.toFixed(1)}%</span>
        </div>
        <div className="w-full h-1.5 bg-text/10 rounded-full overflow-hidden">
          <div
            className="h-full bg-primary transition-all duration-300"
            style={{ width: `${stats.cpu}%` }}
          />
        </div>
      </div>

      {/* Memory */}
      <div className="space-y-1">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-2">
            <HardDrive size={16} className="text-secondary" />
            <span className="text-text/80">RAM</span>
          </div>
          <span className="text-text font-medium">{stats.memory.toFixed(1)}%</span>
        </div>
        <div className="w-full h-1.5 bg-text/10 rounded-full overflow-hidden">
          <div
            className="h-full bg-secondary transition-all duration-300"
            style={{ width: `${stats.memory}%` }}
          />
        </div>
      </div>
    </div>
  );
}
