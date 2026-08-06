'use client';

import React from 'react';
import { motion } from 'framer-motion';

const featuredProjects = [
  {
    title: "RAG-Based AI Knowledge Assistant",
    category: "GEN-AI / MULTI-MODAL PIPELINE",
    description: "Architected an end-to-end multi-modal RAG solution processing 100+ hours of technical audio/text into vector embeddings using OpenAI Whisper STT and LLM endpoints.",
    metrics: "80% Query Latency Cut",
    stack: ["Python", "Whisper STT", "Vector DB", "LLMs", "FastAPI"],
    github: "https://github.com/dhruvsharma-0713/RAG-Teaching-Assistant"
  },
  {
    title: "British Airways Predictive Analytics",
    category: "PREDICTIVE MODELING / MACHINE LEARNING",
    description: "Deployed a Random Forest Classifier to forecast high-value customer booking conversions and optimize customer acquisition strategy.",
    metrics: "85% Model Accuracy",
    stack: ["Python", "Scikit-learn", "Pandas", "Jupyter"],
    github: "https://github.com/dhruvsharma-0713/BA-Data-Science-Simulation"
  },
  {
    title: "TATA GenAI Credit Risk Analytics",
    category: "FINANCIAL RISK / AI SIMULATION",
    description: "Built advanced risk profiling and credit delinquency classification models on enterprise customer financial datasets.",
    metrics: "Optimized Collections Strategy",
    stack: ["Python", "Pandas", "Predictive Modeling", "EDA"],
    github: "https://github.com/dhruvsharma-0713/Micro_Internship_at_TATA-IQ"
  },
  {
    title: "Siemens Operational KPI Automation",
    category: "OPERATIONAL INTELLIGENCE / DASHBOARDS",
    description: "Designed automated reporting dashboards to track project efficiency and synthesize EAC telemetry for large-scale operations.",
    metrics: "15% Resource Allocation Gain",
    stack: ["Python", "KPI Analytics", "Data Visualization", "Pandas"],
    github: "https://github.com/dhruvsharma-0713/Project_Manager_Simulation_at_Forage"
  }
];

const technicalRepos = [
  {
    title: "Automated Daily Briefing System",
    description: "Autonomous Python intelligence workflow aggregating, summarizing, and delivering daily briefings.",
    stack: "Python • Automation • LLM",
    github: "https://github.com/dhruvsharma-0713/Automated-Daily-Briefing"
  },
  {
    title: "Automated Data Pipeline Engine",
    description: "End-to-end Python pipeline engineered for data extraction, transformation, and automated loading.",
    stack: "Python • ETL • Data Engineering",
    github: "https://github.com/dhruvsharma-0713/Automated-Data-Pipeline-Python"
  },
  {
    title: "House Price Valuation Engine",
    description: "High-precision regression model with feature selection optimizing real estate valuation analytics (R² = 0.829).",
    stack: "Python • Scikit-learn",
    github: "https://github.com/dhruvsharma-0713/Data_Science/tree/main/09_House-price_Prediction"
  },
  {
    title: "Coders of Delhi Recommendation System",
    description: "Content-based recommendation engine categorizing messy interaction logs for technical networking.",
    stack: "Python • Pandas",
    github: "https://github.com/dhruvsharma-0713/Data_Science/tree/main/02_Code_Book"
  },
  {
    title: "Coders of Bangalore Metadata Pipeline",
    description: "Automated data engineering pipeline standardizing unstructured social metadata into JSON (5x speedup).",
    stack: "Python • JSON • Data Engineering",
    github: "https://github.com/dhruvsharma-0713/Coders_of_Bangalore_Data_Pipeline"
  },
  {
    title: "High-Performance Key-Value Storage Engine",
    description: "In-memory custom C/Python key-value storage engine engineered for persistent state management.",
    stack: "Python • Data Structures",
    github: "https://github.com/dhruvsharma-0713/kv-engine"
  }
];

export default function Projects() {
  return (
    <section id="projects" className="py-24 px-6 md:px-16 bg-[#080808] border-b border-white/10">
      <div className="max-w-6xl mx-auto">
        <div className="mb-16">
          <span className="text-xs font-mono text-blue-400 tracking-wider uppercase">Engineering Case Studies</span>
          <h2 className="text-3xl md:text-5xl font-bold text-white mt-2">Production AI & Data Systems</h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-16">
          {featuredProjects.map((project, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: idx * 0.1 }}
              className="bg-[#0e0e11] border border-white/10 rounded-2xl p-8 hover:border-blue-500/50 transition duration-300 flex flex-col justify-between group"
            >
              <div>
                <div className="flex justify-between items-start mb-4">
                  <span className="text-[10px] font-mono text-gray-400 tracking-widest">{project.category}</span>
                  <span className="text-xs font-mono text-emerald-400 border border-emerald-500/30 bg-emerald-500/10 px-2 py-1 rounded">
                    {project.metrics}
                  </span>
                </div>
                <h3 className="text-xl font-bold text-white group-hover:text-blue-400 transition">{project.title}</h3>
                <p className="mt-3 text-gray-400 text-sm leading-relaxed">{project.description}</p>
              </div>

              <div className="mt-8 pt-6 border-t border-white/10 flex items-center justify-between">
                <div className="flex flex-wrap gap-2">
                  {project.stack.map((tech, i) => (
                    <span key={i} className="text-[11px] font-mono text-gray-300 bg-white/5 px-2.5 py-1 rounded">
                      {tech}
                    </span>
                  ))}
                </div>
                <a
                  href={project.github}
                  target="_blank"
                  rel="noreferrer"
                  className="text-gray-400 hover:text-white transition font-mono text-xs flex items-center gap-1 ml-2"
                >
                  Code ↗
                </a>
              </div>
            </motion.div>
          ))}
        </div>

        <div className="pt-12 border-t border-white/10">
          <h3 className="text-lg font-bold text-white mb-6 font-mono">Core GitHub Repositories</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {technicalRepos.map((repo, idx) => (
              <a
                key={idx}
                href={repo.github}
                target="_blank"
                rel="noreferrer"
                className="bg-[#0b0b0d] border border-white/10 rounded-xl p-5 hover:border-white/30 transition block group"
              >
                <div className="flex justify-between items-start">
                  <h4 className="text-sm font-bold text-white group-hover:text-blue-400 transition">{repo.title}</h4>
                  <span className="text-xs text-gray-500">↗</span>
                </div>
                <p className="text-xs text-gray-400 mt-2 line-clamp-2">{repo.description}</p>
                <p className="text-[11px] font-mono text-gray-500 mt-4">{repo.stack}</p>
              </a>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}