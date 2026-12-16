import type { Config } from 'tailwindcss'

export default <Partial<Config>>{
  content: [
    './components/**/*.{vue,js,ts}',
    './layouts/**/*.vue',
    './pages/**/*.vue',
    './composables/**/*.{js,ts}',
    './app.vue'
  ],
  theme: {
    extend: {
      colors: {
        forest: {
          50: '#F2F7F4',
          100: '#E1EDE6',
          200: '#C3DCD0',
          500: '#2D6A4F',
          600: '#22543E',
          700: '#1B4332',
          800: '#143326',
          900: '#0E241B'
        },
        gold: {
          50: '#FCF9F0',
          100: '#F7EED6',
          400: '#D4AF37',
          500: '#B89028',
          600: '#96731D',
          700: '#755915'
        },
        sage: {
          50: '#F5F9F7',
          100: '#E8F1EC',
          200: '#CFE2D8',
          500: '#6B9B82',
          600: '#537E68'
        },
        charcoal: {
          700: '#374151',
          800: '#1F2937',
          900: '#111827'
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        serif: ['Georgia', 'Cambria', 'Times New Roman', 'serif']
      }
    }
  }
}
