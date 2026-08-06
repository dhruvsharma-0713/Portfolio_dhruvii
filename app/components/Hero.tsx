'use client';

import React, { useState } from 'react';
import { motion } from 'framer-motion';
import ModalViewer from './ModalViewer';

export default function Hero() {
  const [isCvOpen, setIsCvOpen] = useState(false);

  return (
    <>
      <section className="relative min-h-screen bg-[#080808] text-white flex flex-col justify-center px-6 md:px-16 pt-20 pb-12 border-b border-white/10">
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-blue-600/10 rounded-full blur-[120px] pointer-events-none" />

        <div className="max-w-6xl mx-auto w-full grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-8">
            <motion.div 
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="inline-flex items-center gap-2 border border-emerald-500/30 bg-emerald-500/10 px-3.5 py-1.5 rounded-full text-xs font-mono text-emerald-400 mb-6"
            >
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              DHRUVII • AVAILABLE FOR CONTRACTS & CONSULTING
            </motion.div>

            <motion.h1 
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="text-4xl sm:text-6xl font-bold tracking-tight leading-[1.1]"
            >
              Hey, I'm Dhruv <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 via-indigo-300 to-purple-500 text-3xl sm:text-5xl font-mono">
                [Dhruvii]
              </span>
            </motion.h1>

            <motion.p 
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="mt-6 text-gray-300 text-base sm:text-lg font-light leading-relaxed max-w-2xl"
            >
              I build practical, high-impact AI architectures and data systems. From custom RAG pipelines and autonomous LLM integrations to predictive machine learning models, I transform raw enterprise data into reliable, scalable solutions.
            </motion.p>

            {/* Primary CTAs */}
            <motion.div 
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.25 }}
              className="mt-8 flex flex-wrap gap-4 items-center"
            >
              <a
                href="#contact"
                className="bg-blue-600 hover:bg-blue-500 text-white font-medium px-6 py-3 rounded-xl transition text-xs sm:text-sm flex items-center gap-2"
              >
                Get in Touch →
              </a>
              <button
                type="button"
                onClick={() => setIsCvOpen(true)}
                className="border border-white/20 bg-white/5 text-white font-medium px-6 py-3 rounded-xl hover:bg-white/10 transition text-xs sm:text-sm flex items-center gap-2"
              >
                <svg className="w-4 h-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                </svg>
                View Resume / CV
              </button>
            </motion.div>

            {/* Sleek Minimalist SVG Icon Row */}
            <motion.div 
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="mt-6 flex items-center gap-5 text-gray-400"
            >
              {/* GitHub */}
              <a href="https://github.com/dhruvsharma-0713" target="_blank" rel="noreferrer" className="hover:text-white transition" title="GitHub">
                <svg className="w-5 h-5 fill-current" viewBox="0 0 24 24">
                  <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/>
                </svg>
              </a>
              {/* LinkedIn */}
              <a href="https://www.linkedin.com/in/dhruviii/" target="_blank" rel="noreferrer" className="hover:text-white transition" title="LinkedIn">
                <svg className="w-5 h-5 fill-current" viewBox="0 0 24 24">
                  <path d="M19 0h-14c-2.761 0-5 2.239-5 5v14c0 2.761 2.239 5 5 5h14c2.762 0 5-2.239 5-5v-14c0-2.761-2.238-5-5-5zm-11 19h-3v-11h3v11zm-1.5-12.268c-.966 0-1.75-.79-1.75-1.764s.784-1.764 1.75-1.764 1.75.79 1.75 1.764-.783 1.764-1.75 1.764zm13.5 12.268h-3v-5.604c0-3.368-4-3.113-4 0v5.604h-3v-11h3v1.765c1.396-2.586 7-2.777 7 2.476v6.759z"/>
                </svg>
              </a>
              {/* WhatsApp */}
              <a href="https://wa.me/918979567990" target="_blank" rel="noreferrer" className="hover:text-emerald-400 transition" title="WhatsApp Chat (+91 8979567990)">
                <svg className="w-5 h-5 fill-current" viewBox="0 0 24 24">
                  <path d="M.057 24l1.687-6.163c-1.041-1.804-1.588-3.849-1.587-5.946.003-6.556 5.338-11.891 11.893-11.891 3.181.001 6.167 1.24 8.413 3.488 2.245 2.248 3.481 5.236 3.48 8.414-.003 6.557-5.338 11.892-11.893 11.892-1.99-.001-3.951-.5-5.688-1.448l-6.305 1.654zm6.597-3.807c1.676.995 3.276 1.591 5.392 1.592 5.448 0 9.886-4.434 9.889-9.885.002-5.462-4.415-9.89-9.881-9.892-5.452 0-9.887 4.434-9.889 9.884-.001 2.225.651 3.891 1.746 5.634l-.999 3.648 3.742-.981zm11.387-5.464c-.074-.124-.272-.198-.57-.347-.297-.149-1.758-.868-2.031-.967-.272-.099-.47-.149-.669.149-.198.297-.768.967-.941 1.165-.173.198-.347.223-.644.074-.297-.149-1.255-.462-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.297-.347.446-.521.151-.172.2-.296.3-.495.099-.198.05-.372-.025-.521-.075-.148-.669-1.611-.916-2.206-.242-.579-.487-.501-.669-.51l-.57-.01c-.198 0-.52.074-.792.372s-1.04 1.016-1.04 2.479 1.065 2.876 1.213 3.074c.149.198 2.095 3.2 5.076 4.487.709.306 1.263.489 1.694.626.712.226 1.36.194 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.695.248-1.29.173-1.414z"/>
                </svg>
              </a>
              {/* Credly */}
              <a href="https://www.credly.com/users/dhruvii/badges/credly" target="_blank" rel="noreferrer" className="hover:text-white transition" title="Credly Badges">
                <svg className="w-5 h-5 fill-current" viewBox="0 0 24 24">
                  <path d="M12 0L1.5 6v12L12 24l10.5-6V6L12 0zm0 3.27l7.5 4.29v8.88L12 20.73l-7.5-4.29V7.56L12 3.27z"/>
                </svg>
              </a>
              {/* Mail */}
              <a href="mailto:dhruvii130723@gmail.com" className="hover:text-white transition" title="Email Direct">
                <svg className="w-5 h-5 fill-current" viewBox="0 0 24 24">
                  <path d="M0 3v18h24v-18h-24zm21.518 2l-9.518 6.013-9.518-6.013h19.036zm-19.518 14v-11.817l10 6.328 10-6.328v11.817h-20z"/>
                </svg>
              </a>
            </motion.div>
          </div>

          <motion.div 
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.2 }}
            className="lg:col-span-4 flex justify-center"
          >
            <div className="relative group">
              <div className="absolute -inset-1 bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl blur opacity-30 group-hover:opacity-75 transition duration-500" />
              <div className="relative w-64 h-64 sm:w-72 sm:h-72 rounded-2xl overflow-hidden border border-white/20 bg-[#101012]">
                <img 
                  src="/profile.jpg" 
                  alt="Dhruv Sharma - Dhruvii" 
                  className="w-full h-full object-cover grayscale hover:grayscale-0 transition duration-500"
                />
              </div>
            </div>
          </motion.div>
        </div>

        <div className="max-w-6xl mx-auto w-full mt-16 pt-8 border-t border-white/10 grid grid-cols-2 md:grid-cols-4 gap-6 font-mono">
          <div>
            <p className="text-2xl font-bold text-white">80%</p>
            <p className="text-xs text-gray-500 uppercase mt-1">Latency Reduction</p>
          </div>
          <div>
            <p className="text-2xl font-bold text-white">85%</p>
            <p className="text-xs text-gray-500 uppercase mt-1">Model Precision</p>
          </div>
          <div>
            <p className="text-xl font-bold text-white">B.Sc. Hons. CS</p>
            <a href="https://www.galgotiasuniversity.edu.in" target="_blank" rel="noreferrer" className="text-xs text-blue-400 hover:underline uppercase mt-1 block">
              Galgotias University ↗
            </a>
          </div>
          <div>
            <p className="text-2xl font-bold text-white">Multi-Modal</p>
            <p className="text-xs text-gray-500 uppercase mt-1">Whisper + RAG</p>
          </div>
        </div>
      </section>

      {/* CV Modal Viewer */}
      <ModalViewer
        isOpen={isCvOpen}
        title="Dhruv Sharma — Curriculum Vitae (Resume)"
        pdfUrl="/Dhruv_CV.pdf"
        onClose={() => setIsCvOpen(false)}
      />
    </>
  );
}