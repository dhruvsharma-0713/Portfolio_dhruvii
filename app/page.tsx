'use client';

import React from 'react';
import Hero from './components/Hero';
import ProfessionalSide from './components/ProfessionalSide';
import RagWidget from './components/RagWidget';
import Projects from './components/Projects';
import Credentials from './components/Credentials';
import ContactFooter from './components/ContactFooter';

export default function Home() {
  return (
    <main className="min-h-screen bg-[#080808] text-white">
      {/* Conversational Hero */}
      <Hero />

      {/* Professional Side Section */}
      <ProfessionalSide />

      {/* Live RAG Interactive Terminal Showcase */}
      <RagWidget />

      {/* B2B Engineering Projects Showcase */}
      <Projects />

      {/* Capability Matrix & Certifications */}
      <Credentials />

      {/* B2B Call to Action & Footer */}
      <ContactFooter />
    </main>
  );
}