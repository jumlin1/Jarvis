'use client';

import { useState } from 'react';
import { JarvisSphere } from '@/src/components/JarvisSphere';
import { PromptBox } from '@/src/components/PromptBox';
import { SystemStatus } from '@/src/components/SystemStatus';
import { useJarvisSocket } from '@/src/hooks/useJarvisSocket';

export default function Home() {
  const { messages, connectionStatus, sendMessage } = useJarvisSocket();
  const [isVoiceMode, setIsVoiceMode] = useState(false);

  const handleSubmit = (message: string, files?: File[]) => {
    // Currently only sending text message
    sendMessage(message);
  };

  const handleVoiceModeToggle = (enabled: boolean) => {
    setIsVoiceMode(enabled);
  };

  return (
    <main className="relative w-screen h-screen overflow-hidden bg-background">
      {/* Connection Status Indicator */}
      <div className="absolute top-4 right-4 z-10">
        <div className="glass px-4 py-2 rounded-full text-sm">
          <span className={`inline-block w-2 h-2 rounded-full mr-2 ${
            connectionStatus === 'connected' ? 'bg-green-500' :
            connectionStatus === 'connecting' ? 'bg-yellow-500' :
            connectionStatus === 'error' ? 'bg-red-500' :
            'bg-gray-500'
          }`} />
          {connectionStatus === 'connected' ? 'Подключено' :
           connectionStatus === 'connecting' ? 'Подключение...' :
           connectionStatus === 'error' ? 'Ошибка' :
           'Отключено'}
        </div>
      </div>

      {/* System Status Widget */}
      <div className="absolute top-4 left-4 z-10 w-64">
        <SystemStatus />
      </div>

      {/* Main Layout */}
      <div className="flex flex-col h-full">
        {/* Dynamic Content Area: Sphere OR Chat */}
        <div className="flex-1 overflow-hidden flex flex-col pt-20">
          {isVoiceMode ? (
            /* Voice Mode: Sphere Container */
            <div className="flex-1 flex items-center justify-center animate-in fade-in zoom-in duration-500">
              <div className="w-[500px] h-[500px]">
                <JarvisSphere
                  status={connectionStatus === 'connected' ? 'idle' : 'thinking'}
                />
              </div>
            </div>
          ) : (
            /* Text Mode: Chat Messages */
            <div className="flex-1 overflow-y-auto px-8 pb-4 animate-in fade-in slide-in-from-bottom-4 duration-300">
              <div className="max-w-3xl mx-auto space-y-4">
                {messages.length === 0 ? (
                  <div className="text-center text-text/50 py-8">
                    <p className="text-lg">Привет! Я Jarvis.</p>
                    <p className="text-sm mt-2">Чем могу помочь?</p>
                  </div>
                ) : (
                  messages.map((msg, idx) => (
                    <div
                      key={idx}
                      className={`glass rounded-lg p-4 ${
                        msg.type === 'command' ? 'ml-auto max-w-[80%]' : 'mr-auto max-w-[80%]'
                      }`}
                    >
                      <div className="text-sm text-text/70 mb-1">
                        {msg.type === 'command' ? 'Вы' : 'Jarvis'}
                      </div>
                      <div className="text-text">{msg.content}</div>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </div>

        {/* Prompt Box */}
        <div className="px-8 pb-8 pt-4">
          <div className="max-w-3xl mx-auto">
            <PromptBox
              onSubmit={handleSubmit}
              disabled={connectionStatus !== 'connected'}
              onVoiceModeToggle={handleVoiceModeToggle}
            />
          </div>
        </div>
      </div>
    </main>
  );
}
