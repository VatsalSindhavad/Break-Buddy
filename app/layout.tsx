import type { Metadata } from 'next';
import './globals.css';
import './extra.css';
export const metadata: Metadata = { title: 'Break Buddy — Stay close to the game', description: 'A match-aware cricket break companion prototype.' };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
