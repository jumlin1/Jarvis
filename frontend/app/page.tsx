'use client';

import { useState, useEffect, useRef } from 'react';
import { VoicePoweredOrb } from '@/components/ui/voice-powered-orb';
import { PromptInputBox } from '@/components/ui/ai-prompt-box';
import { SystemStatus } from '@/src/components/SystemStatus';
import { useJarvisSocket } from '@/src/hooks/useJarvisSocket';
import ReactMarkdown from 'react-markdown';

export default function Home() {
  const { messages, connectionStatus, sendMessage } = useJarvisSocket();
  const [isVoiceMode, setIsVoiceMode] = useState(false);
  const [isMicEnabled, setIsMicEnabled] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = (message: string, files?: File[], model?: string) => {
    sendMessage(message, model);
  };

  const handleVoiceModeChange = (enabled: boolean) => {
    setIsVoiceMode(enabled);
  };

  const handleMicEnabledChange = (enabled: boolean) => {
    setIsMicEnabled(enabled);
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
                <VoicePoweredOrb
                  enableVoiceControl={isMicEnabled}
                  hue={connectionStatus === 'connected' ? 0 : 200}
                  className="rounded-xl overflow-hidden"
                />
              </div>
            </div>
          ) : (
            /* Text Mode: Chat Messages */
            <div className="flex-1 overflow-y-auto px-8 pb-4 animate-in fade-in slide-in-from-bottom-4 duration-300 scrollbar-hide">
              <div className="max-w-3xl mx-auto space-y-4">
                {messages.length === 0 ? (
                  <div className="text-center text-text/50 py-8">
                    <p className="text-lg">Привет! Я Jarvis.</p>
                    <p className="text-sm mt-2">Чем могу помочь?</p>
                  </div>
                ) : (
                  <>
                    {messages.map((msg) => (
                      <div
                        key={msg.id || msg.timestamp || Math.random()}
                        className={`glass rounded-lg p-4 ${
                          msg.type === 'command' ? 'ml-auto max-w-[80%]' : 'mr-auto max-w-[80%]'
                        }`}
                      >
                        <div className="text-sm text-text/70 mb-1">
                          {msg.type === 'command' ? 'Вы' : 'Jarvis'}
                        </div>
                        <div className="text-text prose prose-invert max-w-none">
                          <ReactMarkdown>{msg.content}</ReactMarkdown>
                        </div>
                      </div>
                    ))}
                    <div ref={messagesEndRef} />
                  </>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Prompt Box */}
        <div className="px-8 pb-8 pt-4">
          <div className="max-w-3xl mx-auto">
            <PromptInputBox
              onSend={handleSubmit}
              isLoading={connectionStatus !== 'connected'}
              placeholder="Введите сообщение..."
              onVoiceModeChange={handleVoiceModeChange}
              onMicEnabledChange={handleMicEnabledChange}
            />
          </div>
        </div>
      </div>
    </main>
  );
}
