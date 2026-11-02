/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#003B2F',
          50: '#F0F7F4',
          100: '#D9ECE4',
          200: '#B2D9CB',
          300: '#8AC6B2',
          400: '#3D9A7C',
          500: '#006B54',
          600: '#005443',
          700: '#003B2F',
          800: '#002E25',
          900: '#00201A',
          950: '#001410',
        },
        secondary: {
          DEFAULT: '#F5A51C',
          50: '#FEF8EE',
          100: '#FDF0D5',
          200: '#FBE0AB',
          300: '#F8CF81',
          400: '#F6B94E',
          500: '#F5A51C',
          600: '#D98A0D',
          700: '#AA6B08',
          800: '#7B4C05',
          900: '#4F3003',
        },
        tertiary: {
          DEFAULT: '#102820',
          50: '#F2F6F4',
          100: '#E1ECE6',
          500: '#102820',
        },
        surface: {
          cream: '#FFFDF6',
          card: '#FFFFFF',
          border: '#F2EDE4',
          muted: '#F8F6F0',
        },
        status: {
          success: '#059669',
          'success-bg': '#E6F8F0',
          warning: '#D97706',
          'warning-bg': '#FEF3C7',
          error: '#DC2626',
          'error-bg': '#FEE2E2',
        }
      },
      fontFamily: {
        heading: ['"Plus Jakarta Sans"', 'sans-serif'],
        body: ['"Inter"', 'sans-serif'],
      },
      borderRadius: {
        'card-sm': '16px',
        'card-lg': '24px',
        'pill': '9999px',
      },
      boxShadow: {
        'soft': '0 4px 20px -2px rgba(16, 40, 32, 0.06)',
        'elevated': '0 10px 25px -4px rgba(16, 40, 32, 0.1)',
        'bottom-nav': '0 -4px 20px rgba(0, 0, 0, 0.05)',
      },
      minHeight: {
        'touch': '44px',
      },
      minWidth: {
        'touch': '44px',
      }
    },
  },
  plugins: [],
}
