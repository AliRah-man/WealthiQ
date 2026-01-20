'use client';

import { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';

// Types
interface Source {
    id: string;
    preview: string;
    score?: number;
}

interface QueryResponse {
    answer: string;
    sources: Source[];
    relevance_warning?: string;
}

interface HealthResponse {
    status: string;
    index_ready: boolean;
    documents_count?: number;
}

interface Message {
    type: 'user' | 'assistant';
    content: string;
    sources?: Source[];
    warning?: string;
}

export default function Home() {
    const [question, setQuestion] = useState('');
    const [messages, setMessages] = useState<Message[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [indexStatus, setIndexStatus] = useState<HealthResponse | null>(null);
    const [isIndexing, setIsIndexing] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const messagesEndRef = useRef<HTMLDivElement>(null);

    // Check index status on mount
    useEffect(() => {
        checkIndexStatus();
    }, []);

    // Auto-scroll to bottom
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    const checkIndexStatus = async () => {
        try {
            const res = await fetch('/api/health'); // Fixed: use /api/health via proxy
            if (!res.ok) throw new Error('Health check failed');
            const data: HealthResponse = await res.json();
            setIndexStatus(data);
        } catch (err) {
            console.error('Failed to check index status:', err);
        }
    };

    const handleIndex = async () => {
        setIsIndexing(true);
        setError(null);

        try {
            const res = await fetch('/api/index', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
            });

            if (!res.ok) {
                const errorData = await res.json();
                throw new Error(errorData.detail || 'Indexing failed');
            }

            const data = await res.json();
            alert(`✅ ${data.message}`);
            await checkIndexStatus();
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Indexing failed');
        } finally {
            setIsIndexing(false);
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!question.trim()) {
            setError('Please enter a question');
            return;
        }

        if (!indexStatus?.index_ready) {
            setError('Please index the knowledge base first');
            return;
        }

        setError(null);
        const userQuestion = question.trim();
        setQuestion('');

        // Add user message
        setMessages(prev => [...prev, { type: 'user', content: userQuestion }]);
        setIsLoading(true);

        try {
            const res = await fetch('/api/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question: userQuestion }),
            });

            if (!res.ok) {
                const errorData = await res.json();
                throw new Error(errorData.detail || 'Query failed');
            }

            const data: QueryResponse = await res.json();

            // Add assistant message
            setMessages(prev => [
                ...prev,
                {
                    type: 'assistant',
                    content: data.answer,
                    sources: data.sources,
                    warning: data.relevance_warning || undefined,
                },
            ]);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to get response');
            // Remove the user message if query failed
            setMessages(prev => prev.slice(0, -1));
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <main className="min-h-screen flex flex-col">
            {/* Header */}
            <header className="glass-card border-b border-white/10 sticky top-0 z-50">
                <div className="max-w-6xl mx-auto px-6 py-4">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                            {/* Logo/Icon */}
                            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
                                <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                                </svg>
                            </div>
                            <div>
                                <h1 className="text-xl font-bold gradient-text">WealthIQ RAG</h1>
                                <p className="text-sm text-zinc-400">Intelligent Knowledge Assistant</p>
                            </div>
                        </div>

                        {/* Index Status & Button */}
                        <div className="flex items-center gap-4">
                            {indexStatus && (
                                <div className={`status-badge ${indexStatus.index_ready ? 'status-ready' : 'status-not-ready'}`}>
                                    <span className={`w-2 h-2 rounded-full ${indexStatus.index_ready ? 'bg-green-500' : 'bg-red-500'}`}></span>
                                    {indexStatus.index_ready
                                        ? `${indexStatus.documents_count} docs indexed`
                                        : 'Not indexed'}
                                </div>
                            )}
                            <button
                                onClick={handleIndex}
                                disabled={isIndexing}
                                className="btn-secondary flex items-center gap-2"
                            >
                                {isIndexing ? (
                                    <>
                                        <span className="spinner"></span>
                                        Indexing...
                                    </>
                                ) : (
                                    <>
                                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                                        </svg>
                                        Index Documents
                                    </>
                                )}
                            </button>
                        </div>
                    </div>
                </div>
            </header>

            {/* Chat Container */}
            <div className="flex-1 max-w-4xl w-full mx-auto px-6 py-8">
                {/* Welcome Message */}
                {messages.length === 0 && (
                    <div className="text-center py-16">
                        <div className="w-20 h-20 mx-auto mb-6 rounded-2xl bg-gradient-to-br from-primary-500/20 to-accent-500/20 flex items-center justify-center">
                            <svg className="w-10 h-10 text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                            </svg>
                        </div>
                        <h2 className="text-2xl font-semibold mb-3">Welcome to WealthIQ RAG</h2>
                        <p className="text-zinc-400 max-w-md mx-auto mb-8">
                            Ask questions about the WealthIQ platform and get AI-powered answers grounded in our knowledge base.
                        </p>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-w-lg mx-auto">
                            <button
                                onClick={() => setQuestion('What is WealthIQ?')}
                                className="glass-card glass-card-hover p-4 text-left"
                            >
                                <span className="text-primary-400 text-sm">Try asking</span>
                                <p className="text-white mt-1">What is WealthIQ?</p>
                            </button>
                            <button
                                onClick={() => setQuestion('What are the pricing plans?')}
                                className="glass-card glass-card-hover p-4 text-left"
                            >
                                <span className="text-primary-400 text-sm">Try asking</span>
                                <p className="text-white mt-1">What are the pricing plans?</p>
                            </button>
                        </div>
                    </div>
                )}

                {/* Messages */}
                <div className="space-y-6">
                    {messages.map((message, index) => (
                        <div
                            key={index}
                            className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
                        >
                            <div
                                className={`max-w-[85%] ${message.type === 'user'
                                    ? 'bg-gradient-to-r from-primary-600 to-primary-500 rounded-2xl rounded-tr-md px-5 py-3'
                                    : 'glass-card rounded-2xl rounded-tl-md p-5'
                                    }`}
                            >
                                {message.type === 'assistant' ? (
                                    <>
                                        {/* Warning badge */}
                                        {message.warning && (
                                            <div className="flex items-center gap-2 text-yellow-400 text-sm mb-3 pb-3 border-b border-white/10">
                                                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                                                </svg>
                                                {message.warning}
                                            </div>
                                        )}

                                        {/* Answer content */}
                                        <div className="markdown-content text-zinc-200">
                                            <ReactMarkdown>{message.content}</ReactMarkdown>
                                        </div>

                                        {/* Sources */}
                                        {message.sources && message.sources.length > 0 && (
                                            <div className="mt-4 pt-4 border-t border-white/10">
                                                <p className="text-sm text-zinc-400 mb-3 flex items-center gap-2">
                                                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                                    </svg>
                                                    Sources ({message.sources.length})
                                                </p>
                                                <div className="space-y-2">
                                                    {message.sources.map((source, sIndex) => (
                                                        <div key={sIndex} className="source-card">
                                                            <div className="flex items-center justify-between mb-2">
                                                                <span className="text-sm font-medium text-primary-400">{source.id}</span>
                                                                {source.score !== undefined && (
                                                                    <span className="text-xs text-zinc-500">
                                                                        Score: {(source.score * 100).toFixed(1)}%
                                                                    </span>
                                                                )}
                                                            </div>
                                                            <p className="text-sm text-zinc-400 line-clamp-2">{source.preview}</p>
                                                        </div>
                                                    ))}
                                                </div>
                                            </div>
                                        )}
                                    </>
                                ) : (
                                    <p className="text-white">{message.content}</p>
                                )}
                            </div>
                        </div>
                    ))}

                    {/* Loading indicator */}
                    {isLoading && (
                        <div className="flex justify-start">
                            <div className="glass-card rounded-2xl rounded-tl-md px-5 py-4">
                                <div className="flex items-center gap-3">
                                    <span className="spinner"></span>
                                    <span className="text-zinc-400 thinking-pulse">Thinking...</span>
                                </div>
                            </div>
                        </div>
                    )}

                    <div ref={messagesEndRef} />
                </div>
            </div>

            {/* Input Area */}
            <div className="sticky bottom-0 glass-card border-t border-white/10">
                <div className="max-w-4xl mx-auto px-6 py-4">
                    {/* Error Message */}
                    {error && (
                        <div className="mb-4 p-3 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm flex items-center gap-2">
                            <svg className="w-4 h-4 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                            </svg>
                            {error}
                            <button onClick={() => setError(null)} className="ml-auto hover:text-red-300">
                                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                                </svg>
                            </button>
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="flex gap-3">
                        <input
                            type="text"
                            value={question}
                            onChange={(e) => setQuestion(e.target.value)}
                            placeholder="Ask a question about WealthIQ..."
                            className="chat-input flex-1 px-5 py-4 text-base"
                            disabled={isLoading}
                        />
                        <button
                            type="submit"
                            disabled={isLoading || !question.trim()}
                            className="btn-primary flex items-center gap-2 px-6"
                        >
                            {isLoading ? (
                                <span className="spinner"></span>
                            ) : (
                                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                                </svg>
                            )}
                            Send
                        </button>
                    </form>

                    <p className="text-xs text-zinc-500 mt-3 text-center">
                        Answers are generated based on the indexed knowledge base. Always verify important information.
                    </p>
                </div>
            </div>
        </main>
    );
}
