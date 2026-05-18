'use client';

import { useEffect, useState } from 'react';
import { Cpu, HardDrive } from 'lucide-react';
import { invoke } from '@tauri-apps/api/core';

interface SystemStats {
  cpu: number;
  memory: number;
}

export function SystemStatus() {
  const [stats, setStats] = useState<SystemStats>({ cpu: 0, memory: 0 });

  useEffect(() => {
    const fetchStats = async () => {
      // Check if running in Tauri
      if (typeof window !== 'undefined' && '__TAURI__' in window) {
        try {
          const data = await invoke<SystemStats>('get_system_stats');
          setStats(data);
          return;
        } catch (error) {
          console.error('Failed to fetch system stats:', error);
        }
      }

      // Fallback to mock data in browser
      setStats({
        cpu: Math.random() * 100,
        memory: Math.random() * 100,
      });
    };

    // Fetch immediately
    fetchStats();

    // Update every 2 seconds
    const interval = setInterval(fetchStats, 2000);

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
            <HardDrive size={16} className="text-white" />
            <span className="text-text/80">RAM</span>
          </div>
          <span className="text-text font-medium">{stats.memory.toFixed(1)}%</span>
        </div>
        <div className="w-full h-1.5 bg-text/10 rounded-full overflow-hidden">
          <div
            className="h-full bg-white transition-all duration-300"
            style={{ width: `${stats.memory}%` }}
          />
        </div>
      </div>
    </div>
  );
}
