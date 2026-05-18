import { useEffect, useState, useCallback, useRef } from 'react';

export type ConnectionStatus = 'disconnected' | 'connecting' | 'connected' | 'error';

export interface JarvisMessage {
  type: 'command' | 'response' | 'status' | 'error' | 'stream' | 'complete';
  content: string;
  timestamp?: string;
  id?: string;
}

export interface UseJarvisSocketReturn {
  messages: JarvisMessage[];
  connectionStatus: ConnectionStatus;
  sendMessage: (content: string, model?: string) => void;
  clearMessages: () => void;
}

const WS_URL = 'ws://localhost:8000/ws';
const RECONNECT_DELAY = 3000;

export function useJarvisSocket(): UseJarvisSocketReturn {
  const [messages, setMessages] = useState<JarvisMessage[]>([]);
  const [connectionStatus, setConnectionStatus] = useState<ConnectionStatus>('disconnected');
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const streamingMessageRef = useRef<string>('');
  const isStreamingRef = useRef<boolean>(false);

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
          const data = JSON.parse(event.data);

          if (data.type === 'stream') {
            // Accumulate chunks
            streamingMessageRef.current += data.content;
            isStreamingRef.current = true;

            // Update messages with streaming indicator
            setMessages((prev) => {
              const filtered = prev.filter(m => m.id !== 'streaming');
              return [
                ...filtered,
                {
                  type: 'response',
                  content: streamingMessageRef.current,
                  id: 'streaming'
                }
              ];
            });

          } else if (data.type === 'complete') {
            // Finalize streaming message or handle standalone complete
            if (isStreamingRef.current) {
              const finalContent = streamingMessageRef.current;
              setMessages((prev) => {
                const filtered = prev.filter(m => m.id !== 'streaming');
                return [
                  ...filtered,
                  {
                    type: 'response',
                    content: finalContent,
                    timestamp: data.timestamp,
                    id: `msg-${Date.now()}`
                  }
                ];
              });
              streamingMessageRef.current = '';
              isStreamingRef.current = false;
            } else if (data.content) {
              // Standalone complete message (direct commands)
              setMessages((prev) => [
                ...prev,
                {
                  type: 'response',
                  content: data.content,
                  timestamp: data.timestamp,
                  id: `msg-${Date.now()}`
                }
              ]);
            }

          } else if (data.type === 'error') {
            // Error message
            streamingMessageRef.current = '';
            isStreamingRef.current = false;
            setMessages((prev) => {
              const filtered = prev.filter(m => m.id !== 'streaming');
              return [
                ...filtered,
                {
                  type: 'error',
                  content: data.content,
                  timestamp: data.timestamp,
                  id: `msg-${Date.now()}`
                }
              ];
            });

          } else {
            // Other message types (status, etc) - skip 'command' type from backend echo
            if (data.type !== 'command') {
              const message: JarvisMessage = { ...data, id: `msg-${Date.now()}` };
              setMessages((prev) => [...prev, message]);
            }
          }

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

  const sendMessage = useCallback((content: string, model?: string) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      const message: JarvisMessage = {
        type: 'command',
        content,
        timestamp: new Date().toISOString(),
        id: `msg-${Date.now()}`
      };

      wsRef.current.send(JSON.stringify({ ...message, model }));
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
