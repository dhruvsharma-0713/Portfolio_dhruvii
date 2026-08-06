import './globals.css';

export const metadata = {
  title: 'Dhruv Sharma | AI Engineer & Automation Architect',
  description: 'Enterprise AI Systems & Custom RAG Architectures',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}