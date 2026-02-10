import type { Metadata } from 'next';
import './globals.css';
import { Providers } from '@/components/ui/providers';

export const metadata: Metadata = {
  title: 'Cerberus CTF',
  description: 'Technical Brutalism frontend for Cerberus'
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
