import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'payproof_theme.dart';

/// Theme mode provider — light/dark/system
final themeModeProvider = StateNotifierProvider<ThemeModeNotifier, ThemeMode>((ref) {
  return ThemeModeNotifier();
});

class ThemeModeNotifier extends StateNotifier<ThemeMode> {
  ThemeModeNotifier() : super(ThemeMode.light);

  void setThemeMode(ThemeMode mode) => state = mode;
}

/// PayProof theme extension provider
final payproofThemeExtensionProvider = Provider<PayProofThemeExtension>((ref) {
  final themeMode = ref.watch(themeModeProvider);
  switch (themeMode) {
    case ThemeMode.dark:
      return const PayProofThemeExtension();
    case ThemeMode.light:
    default:
      return const PayProofThemeExtension();
  }
});
