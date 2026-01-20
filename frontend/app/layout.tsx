import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
    title: 'WealthIQ RAG | Intelligent Knowledge Assistant',
    description: 'Ask questions and get AI-powered answers from the WealthIQ knowledge base.',
    keywords: ['WealthIQ', 'RAG', 'AI', 'Knowledge Base', 'Investment', 'Finance'],
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en">
            <head>
                <link rel="preconnect" href="https://fonts.googleapis.com" />
                <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
                <link
                    href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"
                    rel="stylesheet"
                />
            </head>
            <body>{children}</body>
        </html>
    );
}
