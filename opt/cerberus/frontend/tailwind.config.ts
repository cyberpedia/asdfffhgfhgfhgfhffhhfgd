import type { Config } from 'tailwindcss';

const config: Config = {
  content: ['./src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        bg: 'hsl(var(--bg))',
        fg: 'hsl(var(--fg))',
        accent: '#ff5f00'
      }
    }
  },
  darkMode: ['class'],
  plugins: []
};

export default config;
