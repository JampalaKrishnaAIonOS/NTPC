import { useState, useCallback } from 'react';
import { queryData, ChatMessage } from '../services/api';

export const useChatbot = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: '1',
      type: 'bot',
      content: 'Hello! I\'m your NTPC AI Assistant. I can help you analyze power plant data, generate insights, and create visualizations. Ask me anything about your data!',
      timestamp: new Date()
    }
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const [hasPreloadedData, setHasPreloadedData] = useState(true); // Assume data is available

  const addMessage = useCallback((message: Omit<ChatMessage, 'id' | 'timestamp'>) => {
    const newMessage: ChatMessage = {
      ...message,
      id: Date.now().toString(),
      timestamp: new Date()
    };
    setMessages(prev => [...prev, newMessage]);
  }, []);

  const handleSendMessage = useCallback(async (message: string) => {
    if (!message.trim()) return;

    // Add user message
    addMessage({
      type: 'user',
      content: message
    });

    setIsLoading(true);
    try {
      const response = await queryData(message); // No file_id needed - using preloaded data

      if (response.success) {
        if (response.query_type === 'conversational') {
          // Handle conversational response - NEW STRUCTURE
          addMessage({
            type: 'bot',
            content: response.message?.content || response.response || 'Hello! How can I help you today?',
          });
        } else {
          // Handle data query response - NEW STRUCTURE
          addMessage({
            type: 'bot',
            content: response.message?.content || response.explanation || 'Analysis completed successfully.',
            data: {
              sql_query: response.message?.data?.sql_query || response.sql_query,
              results: response.message?.data?.results || response.results,
              visualization: response.message?.data?.visualization || response.visualization
            }
          });
        }
      } else {
        addMessage({
          type: 'bot',
          content: `Error: ${response.error || 'Failed to process your request'}`,
        });
      }
    } catch (error: any) {
      const msg = error?.response?.data?.error || (error instanceof Error ? error.message : 'Unknown error occurred');
      addMessage({
        type: 'bot',
        content: `Error: ${msg}`,
      });
    } finally {
      setIsLoading(false);
    }
  }, [addMessage]);

  const clearChat = useCallback(() => {
    setMessages([
      {
        id: '1',
        type: 'bot',
        content: 'Hello! I\'m your NTPC AI Assistant. I can help you analyze power plant data, generate insights, and create visualizations. Ask me anything about your data!',
        timestamp: new Date()
      }
    ]);
  }, []);

  return {
    messages,
    isLoading,
    hasPreloadedData,
    handleSendMessage,
    clearChat,
    addMessage
  };
};
