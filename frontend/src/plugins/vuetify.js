import { createVuetify } from "vuetify";

export default createVuetify({
  theme: {
    defaultTheme: "proxyLight",
    themes: {
      proxyLight: {
        dark: false,
        colors: {
          background: "#f6f8fb",
          surface: "#ffffff",
          primary: "#2454a6",
          secondary: "#2d7a78",
          error: "#ba1a1a",
          info: "#355f8f",
          success: "#2e7d32",
          warning: "#956700",
        },
      },
    },
  },
});
