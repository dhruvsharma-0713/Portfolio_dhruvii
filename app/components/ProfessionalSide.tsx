'use client';

import React from 'react';
import { motion } from 'framer-motion';

const coreAreas = [
  "AI Engineering",
  "LLM Apps (RAG / Agents)",
  "Data Science",
  "Machine Learning",
  "Backend APIs (FastAPI / Django)",
  "Predictive Analytics",
  "Python Automation",
  "Vector DBs & Embeddings",
  "Scikit-learn & Pandas"
];

const educationTimeline = [
  {
    degree: "B.Sc. Hons. Computer Science (Spec. Data Science)",
    institution: "Galgotias University",
    link: "https://www.galgotiasuniversity.edu.in",
    dates: "2022 – 2026"
  },
  {
    degree: "Class 12th (Senior Secondary - CBSE)",
    institution: "Sunrise Global School",
    link: "https://sunriseglobalschool.com/",
    dates: "2021 – 2022"
  },
  {
    degree: "Class 10th (Secondary Schooling - CBSE)",
    institution: "Saint Momina School",
    link: "https://saintmominaschooljnp.in/",
    dates: "2019 – 2020"
  }
];

export default function ProfessionalSide() {
  return (
    <section id="about" className="py-20 px-6 md:px-16 bg-[#0a0a0d] border-b border-white/10">
      <div className="max-w-6xl mx-auto">
        <div className="mb-12">
          <span className="text-xs font-mono text-blue-400 tracking-wider uppercase">Context & Background</span>
          <h2 className="text-3xl md:text-5xl font-bold text-white mt-2">My Professional Side</h2>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-start">
          
          {/* Left Column: Personal Summary & Specs */}
          <motion.div 
            initial={{ opacity: 0, y: 15 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="lg:col-span-6 bg-[#050507] border border-white/10 rounded-2xl p-6 sm:p-8 flex flex-col justify-between"
          >
            <div>
              <p className="text-gray-300 text-sm sm:text-base leading-relaxed">
                I am a developer focused on building scalable software systems and applied AI models that solve real-world problems. I bridge Data Science with intelligent machine learning workflows, autonomous RAG pipelines, crafting robust backend APIs, and automated analytics solutions designed for production environments.
              </p>

              <div className="mt-8 space-y-3 font-mono text-xs text-gray-400">
                <div className="flex items-center gap-3">
                  <svg className="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                  </svg>
                  <a href="mailto:dhruvii130723@gmail.com" className="hover:text-white transition">dhruvii130723@gmail.com</a>
                </div>
                <div className="flex items-center gap-3">
                  <svg className="w-4 h-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                  </svg>
                  <span>Delhi NCR, India</span>
                </div>
                <div className="flex items-center gap-3">
                  <svg className="w-4 h-4 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 14l9-5-9-5-9 5 9 5z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 14l6.16-3.422a12.083 12.083 0 01.665 6.479A11.952 11.952 0 0112 20.055a11.952 11.952 0 01-6.824-2.998 12.078 12.078 0 01.665-6.479L12 14z" />
                  </svg>
                  <span>B.Sc. Hons. CS (Spec. Data Science)</span>
                </div>
              </div>
            </div>

            <div className="mt-8 pt-6 border-t border-white/10">
              <h4 className="text-xs font-mono text-gray-400 uppercase tracking-wider mb-3">Core Expertise</h4>
              <div className="flex flex-wrap gap-2">
                {coreAreas.map((area, idx) => (
                  <span key={idx} className="text-xs font-mono text-gray-300 bg-white/5 border border-white/10 px-3 py-1.5 rounded-full">
                    {area}
                  </span>
                ))}
              </div>
            </div>
          </motion.div>

          {/* Right Column: Academic Journey Timeline */}
          <motion.div 
            initial={{ opacity: 0, y: 15 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: 0.1 }}
            className="lg:col-span-6 space-y-4"
          >
            <h3 className="text-xl font-bold text-white mb-6">Education</h3>
            
            {educationTimeline.map((edu, idx) => (
              <div 
                key={idx}
                className="bg-[#050507] border border-white/10 rounded-2xl p-6 hover:border-blue-500/40 transition group"
              >
                <div className="flex justify-between items-start">
                  <div>
                    <h4 className="text-base font-bold text-white group-hover:text-blue-400 transition">{edu.degree}</h4>
                    <a href={edu.link} target="_blank" rel="noreferrer" className="text-xs font-mono text-blue-400 hover:underline mt-1 block">
                      {edu.institution} ↗
                    </a>
                  </div>
                  <span className="text-xs font-mono text-gray-500 bg-white/5 border border-white/10 px-2.5 py-1 rounded">
                    {edu.dates}
                  </span>
                </div>
              </div>
            ))}
          </motion.div>

        </div>
      </div>
    </section>
  );
}