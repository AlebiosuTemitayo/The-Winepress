import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.winepress.app',
  appName: 'The Winepress',
  webDir: 'www',
  // The WebView loads the deployed Django app URL.
  // Override at build time via CAPACITOR_SERVER_URL env var if needed.
  server: {
    url: process.env.CAPACITOR_SERVER_URL || 'https://the-winepress.onrender.com',
    cleartext: false,
    androidScheme: 'https',
  },
  plugins: {
    StatusBar: {
      backgroundColor: '#5A2340',
      style: 'DARK',
      overlaysWebView: false,
    },
    App: {
      // Keep the app alive in background for notifications
      backgroundColor: '#F8F2E6',
    },
  },
  android: {
    // Build for a wide range of Android versions
    minSdkVersion: 21,
    targetSdkVersion: 34,
    buildOptions: {
      keystorePath: undefined,
      keystorePassword: undefined,
      keystoreAlias: undefined,
      keystoreAliasPassword: undefined,
      releaseType: 'APK',
    },
  },
};

export default config;
