'use client';

import React, { useState, useRef, KeyboardEvent } from 'react';
import { Send, Mic, MicOff } from 'lucide-react';

interface PromptBoxProps {
  onSubmit: (message: string) => void;
  disabled?: boolean;
  placeholder?: string;
  onVoiceModeToggle?: (enabled: boolean) => void;
}

export function PromptBox({
  onSubmit,
  disabled = false,
  placeholder = 'Спросите Jarvis...',
  onVoiceModeToggle,
}: PromptBoxProps) {
  const [input, setInput] = useState('');
  const [isVoiceMode, setIsVoiceMode] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = () => {
    if (input.trim() && !disabled) {
      onSubmit(input.trim());
      setInput('');
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleInput = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value);

    // Auto-resize textarea
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  };

  const toggleVoiceMode = () => {
    const newMode = !isVoiceMode;
    setIsVoiceMode(newMode);
    if (onVoiceModeToggle) {
      onVoiceModeToggle(newMode);
    }
  };

  return (
    <div className="glass rounded-lg p-4 shadow-lg border border-white/20">
      <div className="flex items-end gap-3">
        <textarea
          ref={textareaRef}
          value={input}
          onChange={handleInput}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder={placeholder}
          rows={1}
          className="flex-1 bg-transparent text-text placeholder:text-text/50 resize-none outline-none min-h-[40px] max-h-[200px] overflow-y-auto"
          style={{ fontFamily: 'Inter, sans-serif' }}
        />
        <button
          onClick={toggleVoiceMode}
          className="flex-shrink-0 w-10 h-10 rounded-md bg-secondary/20 text-secondary flex items-center justify-center transition-all hover:bg-secondary/30 hover:scale-105"
          aria-label="Toggle voice mode"
        >
          {isVoiceMode ? <MicOff size={18} /> : <Mic size={18} />}
        </button>
        <button
          onClick={handleSubmit}
          disabled={disabled || !input.trim()}
          className="flex-shrink-0 w-10 h-10 rounded-md bg-cta text-white flex items-center justify-center transition-all hover:opacity-90 hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100"
          aria-label="Send message"
        >
          <Send size={18} />
        </button>
      </div>
    </div>
  );
}
