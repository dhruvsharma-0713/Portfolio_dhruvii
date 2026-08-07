import type { Metadata, Viewport } from 'next';
import './globals.css';

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  maximumScale: 5,
  themeColor: '#080808',
};

export const metadata: Metadata = {
  metadataBase: new URL('https://dhruvii.vercel.app'),
  title: 'Dhruv Sharma (Dhruvii) | AI Engineer & Automation Architect',
  description: 'Enterprise AI Systems, Custom RAG Architectures, and Autonomous LLM Integrations by Dhruv Sharma (Dhruvii).',
  keywords: [
    'Dhruvii',
    'Dhruv Sharma',
    'AI Engineer',
    'Automation Architect',
    'RAG Architectures',
    'LLM Integration',
    'AI Developer',
    'Dhruvii Agency',
    'Machine Learning',
    'Fullstack AI'
  ],
  authors: [{ name: 'Dhruv Sharma (Dhruvii)', url: 'https://dhruvii.vercel.app' }],
  creator: 'Dhruv Sharma (Dhruvii)',
  publisher: 'Dhruvii',
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: 'https://dhruvii.vercel.app',
    title: 'Dhruv Sharma (Dhruvii) | AI Engineer & Automation Architect',
    description: 'Enterprise AI Systems, Custom RAG Architectures, and Autonomous LLM Integrations by Dhruv Sharma (Dhruvii).',
    siteName: 'Dhruvii',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Dhruv Sharma (Dhruvii) | AI Engineer & Automation Architect',
    description: 'Enterprise AI Systems & Custom RAG Architectures by Dhruv Sharma (Dhruvii).',
  },
  alternates: {
    canonical: 'https://dhruvii.vercel.app',
  },
};

const jsonLd = {
  '@context': 'https://schema.org',
  '@graph': [
    {
      '@type': 'Person',
      '@id': 'https://dhruvii.vercel.app/#person',
      'name': 'Dhruv Sharma',
      'alternateName': 'Dhruvii',
      'url': 'https://dhruvii.vercel.app',
      'jobTitle': 'AI Engineer & Automation Architect',
      'sameAs': [
        'https://github.com/dhruvsharma-0713',
        'https://www.linkedin.com/in/dhruviii/',
        'https://www.credly.com/users/dhruvii/badges/credly'
      ],
      'knowsAbout': [
        'Artificial Intelligence',
        'Retrieval-Augmented Generation (RAG)',
        'Machine Learning',
        'Fullstack Web Development',
        'Python',
        'Next.js'
      ]
    },
    {
      '@type': 'WebSite',
      '@id': 'https://dhruvii.vercel.app/#website',
      'url': 'https://dhruvii.vercel.app',
      'name': 'Dhruvii | AI Engineer Portfolio',
      'publisher': { '@id': 'https://dhruvii.vercel.app/#person' }
    }
  ]
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
      </head>
      <body className="overflow-x-hidden antialiased bg-[#080808] text-white">
        {children}
      </body>
    </html>
  );
}