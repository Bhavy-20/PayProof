import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';
import 'package:payproof/app/core/router/app_router.dart';
import 'package:payproof/app/core/theme/theme_provider.dart';
import 'package:payproof/app/core/providers/app_providers.dart';

void main() {
  runApp(const ProviderScope(child: PayProofApp()));
}

class PayProofApp extends ConsumerWidget {
  const PayProofApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final themeMode = ref.watch(themeModeProvider);

    return MaterialApp.router(
      title: 'PayProof',
      routerConfig: appRouter,
      theme: payproofLightTheme,
      darkTheme: payproofDarkTheme,
      themeMode: themeMode,
      debugShowCheckedModeBanner: false,
    );
  }
}
