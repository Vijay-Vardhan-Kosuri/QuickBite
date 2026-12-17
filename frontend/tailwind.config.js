/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#FDF3F0',
          100: '#FCE4DD',
          500: '#C84B31',
          600: '#B03D25',
          700: '#8F311D',
        },
        surface: {
          DEFAULT: '#FAF8F5',
          card: '#FFFFFF',
          muted: '#F3EFEA',
        },
        ink: {
          DEFAULT: '#1E1B18',
          muted: '#6B625B',
        },
      },
    },
  },
  plugins: [],
}
