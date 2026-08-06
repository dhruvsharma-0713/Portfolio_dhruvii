'use client';

import React, { useState } from 'react';
import ModalViewer from './ModalViewer';

const skillsMatrix = [
  {
    category: "AI Architecture & GenAI",
    skills: ["RAG Pipelines", "LLM Integration", "Whisper STT", "Vector DBs", "Predictive Analytics", "Prompt Engineering"]
  },
  {
    category: "Languages & Frameworks",
    skills: ["Python", "SQL", "Django", "FastAPI", "JSON", "Scikit-learn"]
  },
  {
    category: "Data Analysis & Tools",
    skills: ["Pandas", "NumPy", "Matplotlib", "Seaborn", "Git / GitHub", "VS Code", "Linux"]
  }
];

const certifications = [
  {
    title: "AI Fundamentals",
    issuer: "IBM SkillsBuild",
    date: "March 2026",
    description: "Foundational AI architecture principles, machine learning paradigms, and neural networks.",
    link: "/certificates/ibm-ai-fundamentals.pdf"
  },
  {
    title: "Data Analysis with Python",
    issuer: "IBM SkillsBuild",
    date: "March 2026",
    description: "Exploratory data analysis, statistical modeling, and data wrangling with Pandas & NumPy.",
    link: "/certificates/ibm-data-analysis.pdf"
  },
  {
    title: "Data Visualization with Python",
    issuer: "IBM SkillsBuild",
    date: "March 2026",
    description: "Interactive dashboard generation and data storytelling with Matplotlib & Seaborn.",
    link: "/certificates/ibm-data-visualization.pdf"
  },
  {
    title: "Python for Data Science",
    issuer: "IBM SkillsBuild",
    date: "Certified",
    description: "Data structures, API manipulation, and computational logic with Python.",
    link: "/certificates/ibm-python-ds.pdf"
  },
  {
    title: "Job Ready Data Science Course",
    issuer: "Code With Harry",
    date: "September 2025",
    description: "Comprehensive end-to-end data science bootcamp covering algorithms, SQL, and ML production.",
    link: "/certificates/cwh-data-science.pdf"
  },
  {
    title: "GenAI Powered Data Analytics",
    issuer: "TATA (Forage)",
    date: "October 2025",
    description: "AI delinquency modeling and risk profiling for executive collections strategy.",
    link: "/certificates/tata-forage.pdf"
  },
  {
    title: "Commercial Project Management",
    issuer: "SIEMENS (Forage)",
    date: "October 2025",
    description: "EAC telemetry forecasting, project planning, and KPI dashboard optimization.",
    link: "/certificates/siemens-forage.pdf"
  },
  {
    title: "Data Science Job Simulation",
    issuer: "British Airways (Forage)",
    date: "November 2025",
    description: "Customer booking predictive modeling and lounge eligibility analysis at Heathrow T3.",
    link: "/certificates/british-airways-forage.pdf"
  }
];

export default function Credentials() {
  const [selectedCert, setSelectedCert] = useState<{ title: string; link: string } | null>(null);

  return (
    <>
      <section id="credentials" className="py-24 px-6 md:px-16 bg-[#0c0c0e] border-b border-white/10">
        <div className="max-w-6xl mx-auto">
          <div className="mb-16">
            <span className="text-xs font-mono text-blue-400 tracking-wider uppercase">Verified Capability & Credentials</span>
            <h2 className="text-3xl md:text-5xl font-bold text-white mt-2">Skills & Certifications</h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-16">
            {skillsMatrix.map((group, idx) => (
              <div key={idx} className="bg-[#050507] border border-white/10 rounded-2xl p-6">
                <h3 className="text-sm font-mono text-blue-400 mb-4 tracking-wide">{group.category}</h3>
                <div className="flex flex-wrap gap-2">
                  {group.skills.map((skill, sIdx) => (
                    <span key={sIdx} className="text-xs font-mono text-gray-300 bg-white/5 border border-white/10 px-3 py-1.5 rounded-lg">
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>

          <div className="pt-12 border-t border-white/10">
            <div className="mb-8">
              <h3 className="text-xl font-bold text-white">Verified Certifications</h3>
              <p className="text-xs text-gray-400 font-mono mt-1">Industry accredited coursework and executive simulations</p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {certifications.map((cert, idx) => (
                <div
                  key={idx}
                  className="bg-[#050507] border border-white/10 rounded-xl p-5 hover:border-blue-500/50 transition group flex flex-col justify-between"
                >
                  <div>
                    <span className="text-[10px] font-mono text-gray-500 uppercase">{cert.issuer}</span>
                    <h4 className="text-sm font-bold text-white group-hover:text-blue-400 transition mt-1">{cert.title}</h4>
                    <p className="text-xs text-gray-400 mt-2 leading-relaxed">{cert.description}</p>
                  </div>
                  <div className="mt-6 flex justify-between items-center text-[10px] font-mono text-gray-500 pt-3 border-t border-white/5">
                    <span>{cert.date}</span>
                    <button
                      type="button"
                      onClick={() => setSelectedCert({ title: cert.title, link: cert.link })}
                      className="text-blue-400 hover:text-white transition font-bold cursor-pointer flex items-center gap-1"
                    >
                      View Certificate ↗
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Certificate Modal Viewer */}
      {selectedCert && (
        <ModalViewer
          isOpen={!!selectedCert}
          title={`${selectedCert.title} — Certificate Preview`}
          pdfUrl={selectedCert.link}
          onClose={() => setSelectedCert(null)}
        />
      )}
    </>
  );
}