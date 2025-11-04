import { useState, useRef, useEffect } from 'react';
import Page from '../components/Page';
import Skeleton from '../components/Skeleton';
import cx from 'classnames';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

export function RouteComponent() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: '� Yo! DJ Apollo in the house! Ready to spin up some fresh tracks and curate the perfect vibe for you. What are we cooking up today?',
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [threadId, setThreadId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      // Connect to LangGraph API
      const langgraphUrl = 'http://127.0.0.1:2024';
      
      // Create or use existing thread
      let currentThreadId = threadId;
      if (!currentThreadId) {
        console.log('Creating new thread...');
        const threadResponse = await fetch(`${langgraphUrl}/threads`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({}),
        });
        const threadData = await threadResponse.json();
        currentThreadId = threadData.thread_id;
        setThreadId(currentThreadId);
        console.log('Created thread:', currentThreadId);
      }

      // Send message to agent
      console.log('Sending message to agent...', input);
      const response = await fetch(
        `${langgraphUrl}/threads/${currentThreadId}/runs/stream`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            assistant_id: 'ai_dj_agent',
            input: {
              messages: [{ role: 'user', content: input }],
              user_request: input,
            },
            stream_mode: ['messages', 'values'],
          }),
        }
      );

      console.log('Response status:', response.status);
      if (!response.ok) {
        const errorText = await response.text();
        console.error('Error response:', errorText);
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // Stream the response
      const reader = response.body?.getReader();
      const decoder = new TextDecoder();
      const collectedMessages: string[] = [];

      if (reader) {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          const chunk = decoder.decode(value);
          const lines = chunk.split('\n');

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              try {
                const data = JSON.parse(line.slice(6));
                console.log('Received data:', JSON.stringify(data, null, 2));
                
                // LangGraph sends data as an object with a "messages" key
                if (data && data.messages && Array.isArray(data.messages)) {
                  console.log('✅ Processing messages, count:', data.messages.length);
                  
                  // Get all AI messages
                  for (const msg of data.messages) {
                    console.log('📨 Message object:', msg);
                    console.log('📨 Message type:', msg?.type);
                    console.log('📨 Message content:', msg?.content);
                    
                    // Collect AI messages (skip human messages)
                    if (msg?.content && msg?.type === 'ai') {
                      const content = typeof msg.content === 'string' 
                        ? msg.content 
                        : JSON.stringify(msg.content);
                      
                      if (!collectedMessages.includes(content)) {
                        collectedMessages.push(content);
                        console.log('✅ Added AI message:', content.substring(0, 100) + '...');
                      }
                    } else if (msg?.type === 'human') {
                      console.log('⏭️ Skipping user message');
                    }
                  }
                }
              } catch (e) {
                console.error('Error parsing chunk:', e, line);
              }
            }
          }
        }
      }

      console.log('All collected messages:', collectedMessages);

      // Add all assistant responses as separate messages
      if (collectedMessages.length > 0) {
        const aiMessages: Message[] = collectedMessages.map(content => ({
          role: 'assistant',
          content,
          timestamp: new Date(),
        }));
        setMessages((prev) => [...prev, ...aiMessages]);
      } else {
        // DEBUG: If no messages collected, show error
        console.error('⚠️ No messages collected from stream!');
        setMessages((prev) => [
          ...prev,
          { role: 'assistant', content: '⚠️ Yo! Something went wrong - check the console for details!', timestamp: new Date() }
        ]);
      }
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage: Message = {
        role: 'assistant',
        content: '🔌 Yo, looks like the connection dropped! Make sure the LangGraph server is bumping on http://127.0.0.1:2024',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <Page className="mx-auto w-full max-w-6xl py-8">
      <div className="flex items-center gap-6 mb-8">
        <div className="relative w-32 h-32 flex-shrink-0">
          <img 
            src="/dj-apollo.png" 
            alt="DJ Apollo" 
            className="w-full h-full object-contain rounded-lg"
          />
        </div>
        <div>
          <h1 className="text-5xl font-bold mb-2 bg-gradient-to-r from-pink-500 via-purple-500 to-blue-500 text-transparent bg-clip-text">
            DJ Apollo
          </h1>
          <p className="text-gray-400 text-lg">Your AI-Powered Music Curator 🎧</p>
        </div>
      </div>
      <div className="flex h-[calc(100vh-350px)] flex-col">
        {/* Messages Container */}
        <div className="flex-1 overflow-y-auto space-y-4 p-4 bg-black/20 rounded-lg">
          {messages.map((message, index) => (
            <div
              key={index}
              className={cx(
                'flex',
                message.role === 'user' ? 'justify-end' : 'justify-start'
              )}
            >
              <div
                className={cx(
                  'max-w-[70%] rounded-lg p-3',
                  message.role === 'user'
                    ? 'bg-green-600 text-white'
                    : 'bg-gray-200 text-black'
                )}
              >
                <div className="whitespace-pre-wrap">{message.content}</div>
                <div className="text-xs opacity-60 mt-1">
                  {message.timestamp.toLocaleTimeString()}
                </div>
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-gray-200 text-black rounded-lg p-3">
                <div className="flex space-x-2">
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce" />
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce delay-100" />
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce delay-200" />
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="mt-4 flex gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Drop a request... like 'spin me a playlist' or 'show me those API savings'..."
            className="flex-1 bg-white !text-gray-900 placeholder-gray-500 rounded-lg p-3 resize-none focus:outline-none focus:ring-2 focus:ring-green-500 border border-gray-300"
            style={{ color: '#111827' }}
            rows={2}
            disabled={isLoading}
          />
          <button
            onClick={sendMessage}
            disabled={isLoading || !input.trim()}
            className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            Send
          </button>
        </div>

        {/* Helper Text */}
        <div className="mt-2 text-sm text-gray-400">
          Try: "Spin me a playlist" or "Drop some beats based on my vibe"
        </div>
      </div>
    </Page>
  );
}

export function LoadingState() {
  return (
    <Page>
      <Skeleton.Text />
    </Page>
  );
}
