import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

const resources = {
  en: {
    translation: {
      // Dashboard keys
      dashboard: 'Dashboard',
      welcome_back: 'Welcome back, {{name}}',
      total_checks: 'Total Checks',
      green_status: 'Green',
      yellow_status: 'Yellow',
      red_status: 'Red',
      risk_distribution: 'Risk Distribution',
      flagged_over_time: 'Flagged Over Time',
      recent_activity: 'Recent Activity',
      no_recent_checks_found: 'No recent checks found.',

      // Analysis & Results keys
      check_link_message: 'Check Link or Message',
      paste_url_message_desc: 'Paste a suspicious SMS, WhatsApp message, or UPI link below to analyze risk.',
      paste_url_placeholder: 'Enter text, URL or UPI ID...',
      analyze: 'Analyze',
      analyzing: 'Analyzing...',
      analysis_results: 'Analysis Results',
      high_risk: 'High Risk Detected',
      medium_risk: 'Medium Risk',
      verify_before_proceeding: 'Please verify recipient details before proceeding.',
      confidence: 'Confidence',
      urls_found: 'URLs Found',
      export_results: 'Export Results',
      loading_results: 'Loading results...',
      results_for_check: 'Results for Check',
      risk_score: 'Risk Score',
      module_breakdown: 'Module Breakdown',
      reasons: 'Reasons',
      recommended_action: 'Recommended Action',

      // Status & Levels
      safe: 'Safe',
      green_status: 'Safe',
      yellow_status: 'Warning',
      red_status: 'Danger',

      // Login / Register keys
      sign_in: 'Sign In',
      enter_phone: 'Enter your phone number to get started',
      phone_number: 'Phone Number',
      new_user: 'New user? Create account',
      otp_will_be_sent: 'A one-time passcode will be sent to {{phone}}',
      send_otp: 'Send OTP',
      sending_otp: 'Sending...',
      verify_otp: 'Verify OTP',
      otp_sent_to: 'A one-time passcode will be sent to {{phone}}',
      enter_otp: 'Enter the 6-digit code',
      verify: 'Verify',
      verifying: 'Verifying...',
      change_phone: 'Change phone number',
      creating_account: 'Creating...',
      create_account: 'Create Account',
      create_account_btn: 'Create Account',
      join_payproof: 'Join PayProof today',
      full_name: 'Full Name',
      already_have_account: 'Already have an account?',
      sign_in: 'Sign In',

      // Common
      loading: 'Loading...',
      please_log_in: 'Please log in',
    },
  },
};

i18n.use(initReactI18next).init({
  resources,
  lng: 'en',
  fallbackLng: 'en',
  interpolation: {
    escapeValue: false,
  },
});

export default i18n;