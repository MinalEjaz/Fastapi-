/**
 * Salesforce CRM Theme
 * Official Salesforce brand colors and design tokens
 */

export const salesforceTheme = {
  // Primary Colors (Salesforce Blue)
  primary: {
    main: '#00A1E0',      // Salesforce Blue
    dark: '#1798C1',      // Darker blue
    light: '#E5F5FC',     // Light blue background
    contrast: '#FFFFFF',  // White text on blue
  },

  // Secondary Colors
  secondary: {
    main: '#16325C',      // Salesforce Dark Blue
    dark: '#0F1F3A',      // Very dark blue
    light: '#F3F4F6',     // Light gray
  },

  // Status Colors
  success: {
    main: '#2E844A',      // Salesforce Green
    light: '#E8F5E9',     // Light green background
  },
  
  warning: {
    main: '#FFB75D',      // Salesforce Orange
    light: '#FFF3E0',     // Light orange background
  },
  
  error: {
    main: '#C23934',      // Salesforce Red
    light: '#FFEBEE',     // Light red background
  },

  // Neutral Colors
  neutral: {
    white: '#FFFFFF',
    gray50: '#FAFAFA',
    gray100: '#F5F5F5',
    gray200: '#EEEEEE',
    gray300: '#E0E0E0',
    gray400: '#BDBDBD',
    gray500: '#9E9E9E',
    gray600: '#757575',
    gray700: '#616161',
    gray800: '#424242',
    gray900: '#212121',
    black: '#000000',
  },

  // Text Colors
  text: {
    primary: '#16325C',   // Dark blue for main text
    secondary: '#706E6B', // Gray for secondary text
    disabled: '#C9C7C5',  // Light gray for disabled
    inverse: '#FFFFFF',   // White text on dark backgrounds
  },

  // Background Colors
  background: {
    default: '#FFFFFF',
    paper: '#FAFAFA',
    hover: '#F3F4F6',
    active: '#E5F5FC',
  },

  // Border Colors
  border: {
    default: '#DDDBDA',
    light: '#EEEEEE',
    dark: '#C9C7C5',
  },

  // Shadows (Salesforce-style)
  shadows: {
    sm: '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
    md: '0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)',
    lg: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
  },

  // Typography
  typography: {
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
    fontSize: {
      xs: '11px',
      sm: '12px',
      base: '14px',
      md: '16px',
      lg: '18px',
      xl: '20px',
      '2xl': '24px',
    },
    fontWeight: {
      normal: 400,
      medium: 500,
      semibold: 600,
      bold: 700,
    },
  },

  // Spacing
  spacing: {
    xs: '4px',
    sm: '8px',
    md: '12px',
    lg: '16px',
    xl: '20px',
    '2xl': '24px',
    '3xl': '32px',
  },

  // Border Radius
  borderRadius: {
    sm: '4px',
    md: '8px',
    lg: '12px',
    xl: '16px',
    full: '9999px',
  },
};
