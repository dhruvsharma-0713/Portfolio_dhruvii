'use client';

import React from 'react';

export default function ContactFooter() {
  return (
    <footer id="contact" className="py-24 px-6 md:px-16 bg-[#050507] relative overflow-hidden">
      <div className="absolute bottom-0 right-1/4 w-[400px] h-[400px] bg-purple-600/10 rounded-full blur-[140px] pointer-events-none" />

      <div className="max-w-6xl mx-auto">
        <div className="bg-gradient-to-b from-[#0f0f14] to-[#0a0a0d] border border-white/15 rounded-3xl p-8 sm:p-14 relative overflow-hidden shadow-2xl">
          <div className="max-w-2xl">
            <span className="text-xs font-mono text-emerald-400 tracking-wider uppercase border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 rounded-full">
              Direct Engagement
            </span>
            <h2 className="text-3xl sm:text-5xl font-bold text-white mt-6 leading-tight">
              Ready to automate workflows with custom AI architectures?
            </h2>
            <p className="mt-4 text-gray-400 text-sm sm:text-base leading-relaxed">
              Whether you need bespoke RAG pipelines, predictive analytics models, or autonomous LLM integration, let's discuss your enterprise requirements.
            </p>

            <div className="mt-8 flex flex-wrap gap-4 items-center">
              <a
                href="mailto:dhruvii130723@gmail.com"
                className="bg-white text-black font-semibold px-6 py-3.5 rounded-xl hover:bg-gray-200 transition text-xs sm:text-sm"
              >
                Schedule Architecture Call ↗
              </a>
              <a
                href="https://wa.me/918979567990"
                target="_blank"
                rel="noreferrer"
                className="bg-emerald-600 text-white font-semibold px-6 py-3.5 rounded-xl hover:bg-emerald-500 transition text-xs sm:text-sm flex items-center gap-2"
              >
                <svg className="w-4 h-4 fill-current" viewBox="0 0 24 24">
                  <path d="M.057 24l1.687-6.163c-1.041-1.804-1.588-3.849-1.587-5.946.003-6.556 5.338-11.891 11.893-11.891 3.181.001 6.167 1.24 8.413 3.488 2.245 2.248 3.481 5.236 3.48 8.414-.003 6.557-5.338 11.892-11.893 11.892-1.99-.001-3.951-.5-5.688-1.448l-6.305 1.654zm6.597-3.807c1.676.995 3.276 1.591 5.392 1.592 5.448 0 9.886-4.434 9.889-9.885.002-5.462-4.415-9.89-9.881-9.892-5.452 0-9.887 4.434-9.889 9.884-.001 2.225.651 3.891 1.746 5.634l-.999 3.648 3.742-.981zm11.387-5.464c-.074-.124-.272-.198-.57-.347-.297-.149-1.758-.868-2.031-.967-.272-.099-.47-.149-.669.149-.198.297-.768.967-.941 1.165-.173.198-.347.223-.644.074-.297-.149-1.255-.462-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.297-.347.446-.521.151-.172.2-.296.3-.495.099-.198.05-.372-.025-.521-.075-.148-.669-1.611-.916-2.206-.242-.579-.487-.501-.669-.51l-.57-.01c-.198 0-.52.074-.792.372s-1.04 1.016-1.04 2.479 1.065 2.876 1.213 3.074c.149.198 2.095 3.2 5.076 4.487.709.306 1.263.489 1.694.626.712.226 1.36.194 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.695.248-1.29.173-1.414z"/>
                </svg>
                WhatsApp Chat (+91 8979567990) ↗
              </a>
              <a
                href="https://www.linkedin.com/in/dhruviii/"
                target="_blank"
                rel="noreferrer"
                className="border border-white/20 bg-white/5 text-white font-semibold px-6 py-3.5 rounded-xl hover:bg-white/10 transition text-xs sm:text-sm"
              >
                Connect on LinkedIn ↗
              </a>
            </div>
          </div>
        </div>

        <div className="mt-20 pt-8 border-t border-white/10 flex flex-col sm:flex-row justify-between items-center gap-4 text-xs font-mono text-gray-500">
          <div>
            <span className="text-white font-bold tracking-wider">Dhruvii</span> © {new Date().getFullYear()} — Engineered by Dhruv Sharma.
          </div>
          <div className="flex gap-6">
            <a href="https://github.com/dhruvsharma-0713" target="_blank" rel="noreferrer" className="hover:text-white transition">
              GitHub
            </a>
            <a href="https://www.linkedin.com/in/dhruviii/" target="_blank" rel="noreferrer" className="hover:text-white transition">
              LinkedIn
            </a>
            <a href="https://www.instagram.com/_me_dhruvii?igsh=dXd0bTRla25rbTRz" target="_blank" rel="noreferrer" className="hover:text-white transition">
              Instagram
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
}