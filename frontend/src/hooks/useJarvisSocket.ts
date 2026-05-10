import { useEffect, useState, useCallback, useRef } from 'react';

export type ConnectionStatus = 'disconnected' | 'connecting' | 'connected' | 'error';

export interface JarvisMessage {
  type: 'command' | 'response' | 'status' | 'error';
  content: string;
  timestamp?: string;
}

export interface UseJarvisSocketReturn {
  messages: JarvisMessage[];
  connectionStatus: ConnectionStatus;
  sendMessage: (content: string) => void;
  clearMessages: () => void;
}

const WS_URL = 'ws://localhost:8000/ws';
const RECONNECT_DELAY = 3000;

export function useJarvisSocket(): UseJarvisSocketReturn {
  const [messages, setMessages] = useState<JarvisMessage[]>([]);
  const [connectionStatus, setConnectionStatus] = useState<ConnectionStatus>('disconnected');
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    setConnectionStatus('connecting');

    try {
      const ws = new WebSocket(WS_URL);

      ws.onopen = () => {
        console.log('WebSocket connected');
        setConnectionStatus('connected');
      };

      ws.onmessage = (event) => {
        try {
          const message: JarvisMessage = JSON.parse(event.data);
          setMessages((prev) => [...prev, message]);
        } catch (error) {
          console.error('Failed to parse message:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setConnectionStatus('error');
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setConnectionStatus('disconnected');
        wsRef.current = null;

        // Auto-reconnect after delay
        reconnectTimeoutRef.current = setTimeout(() => {
          connect();
        }, RECONNECT_DELAY);
      };

      wsRef.current = ws;
    } catch (error) {
      console.error('Failed to create WebSocket:', error);
      setConnectionStatus('error');
    }
  }, []);

  const sendMessage = useCallback((content: string) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      const message: JarvisMessage = {
        type: 'command',
        content,
        timestamp: new Date().toISOString(),
      };

      wsRef.current.send(JSON.stringify(message));
      setMessages((prev) => [...prev, message]);
    } else {
      console.warn('WebSocket not connected');
    }
  }, []);

  const clearMessages = useCallback(() => {
    setMessages([]);
  }, []);

  useEffect(() => {
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [connect]);

  return {
    messages,
    connectionStatus,
    sendMessage,
    clearMessages,
  };
}
