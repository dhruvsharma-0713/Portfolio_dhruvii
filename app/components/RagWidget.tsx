'use client';

import React, { useState } from 'react';
import { motion } from 'framer-motion';

interface MatchedCard {
  id: number;
  videoNumber: string;
  title: string;
  startFormatted: string;
  endFormatted: string;
  scorePercent: number;
  snippet: string;
}

interface ApiResponse {
  answer: string;
  matchedCards: MatchedCard[];
  bestMatchPercent: number;
  latencyMs: number;
  provider: string;
  error?: string;
}

export default function RagWidget() {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<ApiResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const samplePrompts = [
    "Where is HTML Boilerplate explained?",
    "Which video covers CSS Flexbox & Grid?",
    "Where can I find JavaScript Async/Await?",
    "What is taught in Video #1?",
  ];

  const handleRunInference = async (queryToRun?: string) => {
    const activeQuery = (queryToRun !== undefined ? queryToRun : query).trim();
    if (!activeQuery || loading) return;

    if (queryToRun) {
      setQuery(queryToRun);
    }

    setLoading(true);
    setErrorMsg(null);

    try {
      const res = await fetch('/api/rag', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: activeQuery }),
      });

      const result: ApiResponse = await res.json();

      if (!res.ok || result.error) {
        setErrorMsg(result.error || 'Failed to process RAG query.');
      } else {
        setData(result);
      }
    } catch (err) {
      console.error(err);
      setErrorMsg('Network error while connecting to RAG engine.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <section id="rag-demo" className="py-20 px-4 sm:px-6 md:px-16 bg-[#0c0c0e] border-y border-white/10 relative">
      <div className="max-w-5xl mx-auto">
        <div className="flex flex-col md:flex-row md:items-end justify-between mb-8 gap-4">
          <div>
            <span className="text-xs font-mono text-blue-400 tracking-wider uppercase">Interactive AI Systems Showcase</span>
            <h2 className="text-3xl md:text-4xl font-bold text-white mt-1">Live Course RAG & Semantic Search</h2>
          </div>
          <p className="text-gray-400 text-sm max-w-md">
            Query the Sigma Web Development Course knowledge base in real-time. Powered by pre-computed 1024-dim vector embeddings and Groq Llama-3.3-70B.
          </p>
        </div>

        <div className="bg-[#050505] border border-white/15 rounded-xl overflow-hidden shadow-2xl">
          {/* Terminal Top Bar */}
          <div className="bg-[#121214] px-4 py-3 border-b border-white/10 flex flex-wrap items-center justify-between text-xs font-mono text-gray-400 gap-2">
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-red-500/80 inline-block" />
              <span className="w-3 h-3 rounded-full bg-yellow-500/80 inline-block" />
              <span className="w-3 h-3 rounded-full bg-green-500/80 inline-block" />
              <span className="ml-2 text-gray-200 font-medium">rag-node-01.groq.bge-m3</span>
            </div>
            <div className="flex items-center gap-4 text-[11px] sm:text-xs">
              <span>STATUS: <strong className="text-emerald-400">ONLINE</strong></span>
              {data && (
                <>
                  <span>MATCH: <strong className="text-purple-400">{data.bestMatchPercent}% SIMILARITY</strong></span>
                  <span>LATENCY: <strong className="text-blue-400">{data.latencyMs}ms</strong></span>
                </>
              )}
            </div>
          </div>

          <div className="p-4 sm:p-6 font-mono text-sm">
            {/* Input Form */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleRunInference();
              }}
              className="flex flex-col sm:flex-row gap-3"
            >
              <div className="relative flex-1">
                <span className="absolute left-3 top-3 text-blue-400 font-bold">&gt;</span>
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Ask any topic e.g., 'Where is CSS Flexbox explained?'"
                  className="w-full bg-[#0a0a0c] border border-white/10 rounded-lg pl-8 pr-4 py-2.5 text-white placeholder-gray-600 focus:outline-none focus:border-blue-500 transition"
                />
              </div>
              <button
                type="submit"
                disabled={loading || !query.trim()}
                className="bg-blue-600 hover:bg-blue-500 text-white font-sans font-medium px-6 py-2.5 rounded-lg transition disabled:opacity-50 text-xs tracking-wide flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <svg className="animate-spin h-4 w-4 text-white" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
                    </svg>
                    <span>SEARCHING VECTORS...</span>
                  </>
                ) : (
                  'EXECUTE QUERY'
                )}
              </button>
            </form>

            {/* Quick Sample Prompts */}
            <div className="mt-4 flex flex-wrap gap-2 items-center text-xs text-gray-500">
              <span className="font-sans font-medium text-gray-400">Sample Queries:</span>
              {samplePrompts.map((prompt, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => handleRunInference(prompt)}
                  className="hover:text-blue-400 border border-white/10 px-2.5 py-1 rounded bg-white/5 transition text-[11px] font-sans text-gray-300"
                >
                  "{prompt}"
                </button>
              ))}
            </div>

            {/* Error Message */}
            {errorMsg && (
              <div className="mt-6 p-4 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 text-xs">
                {errorMsg}
              </div>
            )}

            {/* Response Content */}
            {data && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
                className="mt-6 space-y-6"
              >
                {/* Generated Answer */}
                <div className="p-5 rounded-lg bg-[#0e1017] border border-blue-500/30 text-gray-200 leading-relaxed text-xs sm:text-sm shadow-inner">
                  <div className="flex items-center justify-between text-xs text-blue-400 font-bold mb-3 border-b border-white/10 pb-2">
                    <span className="flex items-center gap-2">
                      <span className="w-2 h-2 rounded-full bg-blue-400 inline-block animate-pulse" />
                      AI SYNTHESIZED RESPONSE
                    </span>
                    <span className="text-[10px] text-gray-400 font-normal">
                      Provider: {data.provider}
                    </span>
                  </div>
                  <div className="whitespace-pre-wrap font-sans text-sm text-gray-200">
                    {data.answer}
                  </div>
                </div>

                {/* Retrieved Lecture Timestamp Cards */}
                {data.matchedCards && data.matchedCards.length > 0 && (
                  <div>
                    <h4 className="text-xs font-mono text-gray-400 mb-3 flex items-center justify-between">
                      <span>RETRIEVED LECTURE CHUNKS & TIMESTAMPS:</span>
                      <span className="text-blue-400">{data.matchedCards.length} Matches Found</span>
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 font-sans">
                      {data.matchedCards.map((card) => (
                        <div
                          key={card.id}
                          className="bg-[#0b0c10] border border-white/10 hover:border-blue-500/50 p-3.5 rounded-lg transition group"
                        >
                          <div className="flex items-center justify-between mb-1.5">
                            <span className="text-[11px] font-mono text-blue-400 font-semibold bg-blue-500/10 px-2 py-0.5 rounded border border-blue-500/20">
                              Video #{card.videoNumber}
                            </span>
                            <span className="text-[10px] font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                              {card.scorePercent}% Match
                            </span>
                          </div>

                          <h5 className="text-xs font-bold text-white group-hover:text-blue-300 transition line-clamp-1">
                            {card.title}
                          </h5>

                          <div className="text-[11px] font-mono text-purple-300 mt-1 flex items-center gap-1">
                            <span>⏱ Timestamp:</span>
                            <strong className="text-white font-semibold">
                              {card.startFormatted} - {card.endFormatted}
                            </strong>
                          </div>

                          <p className="text-[11px] text-gray-400 mt-2 line-clamp-2 italic leading-snug">
                            "{card.snippet}"
                          </p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </motion.div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}