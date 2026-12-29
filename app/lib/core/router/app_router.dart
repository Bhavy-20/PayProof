import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/providers/app_providers.dart';
import 'package:payproof/app/features/auth/pages/splash_page.dart';
import 'package:payproof/app/features/auth/pages/language_page.dart';
import 'package:payproof/app/features/auth/pages/terms_page.dart';
import 'package:payproof/app/features/auth/pages/phone_entry_page.dart';
import 'package:payproof/app/features/auth/pages/turnstile_page.dart';
import 'package:payproof/app/features/auth/pages/integrity_page.dart';
import 'package:payproof/app/features/auth/pages/otp_entry_page.dart';
import 'package:payproof/app/features/auth/pages/device_binding_page.dart';
import 'package:payproof/app/features/auth/pages/app_pin_page.dart';
import 'package:payproof/app/features/auth/pages/biometric_page.dart';
import 'package:payproof/app/features/auth/pages/permissions_page.dart';
import 'package:payproof/app/features/home/pages/home_page.dart';
import 'package:payproof/app/features/pay/pages/pay_step1_page.dart';
import 'package:payproof/app/features/pay/pages/pay_step2_page.dart';
import 'package:payproof/app/features/pay/pages/pay_step3_page.dart';
import 'package:payproof/app/features/pay/pages/pay_pin_page.dart';
import 'package:payproof/app/features/pay/pages/pay_result_page.dart';
import 'package:payproof/app/features/messages/pages/messages_page.dart';
import 'package:payproof/app/features/settings/pages/settings_page.dart';
import 'package:payproof/app/features/links/pages/analysis_page.dart';

/// PayProof app routes — GoRouter configuration
final GoRouter appRouter = GoRouter(
  initialLocation: '/splash',
  redirect: (context, state) {
    final authState = authStateProvider.read(listenable: null);
    final isAuthenticated = authState.isAuthenticated;
    final isOnboardingComplete = authState.isOnboardingComplete;

    // If not authenticated and not on onboarding pages, go to splash
    final onboardingPages = [
      '/splash', '/language', '/terms', '/phone', '/turnstile',
      '/integrity', '/otp', '/device-binding', '/app-pin', '/biometric',
      '/permissions',
    ];

    if (!isAuthenticated && !onboardingPages.contains(state.location)) {
      return '/splash';
    }

    if (isAuthenticated && !isOnboardingComplete && !onboardingPages.contains(state.location)) {
      return '/splash';
    }

    if (isAuthenticated && isOnboardingComplete && onboardingPages.contains(state.location)) {
      return '/home';
    }

    return null;
  },
  routes: <RouteBase>[
    // Onboarding flow
    GoRoute(path: '/splash', builder: (context, state) => const SplashPage()),
    GoRoute(path: '/language', builder: (context, state) => const LanguagePage()),
    GoRoute(path: '/terms', builder: (context, state) => const TermsPage()),
    GoRoute(path: '/phone', builder: (context, state) => const PhoneEntryPage()),
    GoRoute(path: '/turnstile', builder: (context, state) => const TurnstilePage()),
    GoRoute(path: '/integrity', builder: (context, state) => const IntegrityPage()),
    GoRoute(path: '/otp', builder: (context, state) => const OtpEntryPage()),
    GoRoute(path: '/device-binding', builder: (context, state) => const DeviceBindingPage()),
    GoRoute(path: '/app-pin', builder: (context, state) => const AppPinPage()),
    GoRoute(path: '/biometric', builder: (context, state) => const BiometricPage()),
    GoRoute(path: '/permissions', builder: (context, state) => const PermissionsPage()),

    // Main app
    GoRoute(path: '/home', builder: (context, state) => const HomePage()),

    // Pay flow
    GoRoute(path: '/pay/payee', builder: (context, state) => const PayStep1Page()),
    GoRoute(path: '/pay/amount', builder: (context, state) => const PayStep2Page()),
    GoRoute(path: '/pay/review', builder: (context, state) => const PayStep3Page()),
    GoRoute(path: '/pay/pin', builder: (context, state) => const PayPinPage()),
    GoRoute(path: '/pay/result', builder: (context, state) => const PayResultPage()),

    // Messages
    GoRoute(path: '/messages', builder: (context, state) => const MessagesPage()),

    // Settings
    GoRoute(path: '/settings', builder: (context, state) => const SettingsPage()),
  ],
);
