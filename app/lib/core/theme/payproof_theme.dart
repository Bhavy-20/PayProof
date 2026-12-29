import 'package:flutter/material.dart';

/// PayProof Design Tokens — Midnight Blue + Electric Blue palette
/// All colors defined once here; never hard-code hex values elsewhere.
class PayProofTokens {
  static const Color primary = Color(0xFF2563EB);      // --primary
  static const Color primaryHover = Color(0xFF1D4ED8); // --primary-hover
  static const Color accent = Color(0xFF60A5FA);       // --accent
  static const Color navy = Color(0xFF101828);         // --navy
  static const Color slateDark = Color(0xFF17212F);    // --slate-dark
  static const Color sidebar = Color(0xFF111C2E);      // --sidebar
  static const Color bg = Color(0xFFF1F5F9);           // --bg
  static const Color card = Color(0xFFFFFFFF);         // --card
  static const Color border = Color(0xFFE2E8F0);       // --border
  static const Color text = Color(0xFF101828);         // --text
  static const Color text2 = Color(0xFF64748B);        // --text-2
  static const Color success = Color(0xFF16A34A);      // --success
  static const Color warning = Color(0xFFD97706);      // --warning
  static const Color danger = Color(0xFFDC5252);       // --danger
  static const Color primaryBg = Color(0xFFDBEAFE);    // --primary-bg
  static const Color successBg = Color(0xFFDCFCE7);    // --success-bg
  static const Color warningBg = Color(0xFFFEF3C7);    // --warning-bg
  static const Color dangerBg = Color(0xFFFEE2E2);     // --danger-bg
  static const Color successText = Color(0xFF166534);  // --success-text
  static const Color warningText = Color(0xFF92400E);  // --warning-text
  static const Color dangerText = Color(0xFF991B1B);   // --danger-text
  static const Color sandboxAccent = Color(0xFF4338CA); // --sandbox-accent
  static const Color sandboxContainer = Color(0xFFE0E7FF); // --sandbox-container

  // Type scale
  static const double displaySize = 32;
  static const double h1Size = 24;
  static const double h2Size = 20;
  static const double bodySize = 15;
  static const double smallSize = 13;
  static const double captionSize = 12;

  // Spacing (8-pt grid)
  static const double space1 = 4;
  static const double space2 = 8;
  static const double space3 = 12;
  static const double space4 = 16;
  static const double space5 = 20;
  static const double space6 = 24;
  static const double space8 = 32;
  static const double space10 = 40;

  // Radius
  static const double radiusSm = 10;
  static const double radiusMd = 14;
  static const double radiusLg = 20;
}

/// ThemeExtension for sandbox accent (dark theme derived from navy palette)
class PayProofThemeExtension extends ThemeExtension<PayProofThemeExtension> {
  final Color sandboxAccent;
  final Color sandboxContainer;

  const PayProofThemeExtension({
    this.sandboxAccent = PayProofTokens.sandboxAccent,
    this.sandboxContainer = PayProofTokens.sandboxContainer,
  });

  @override
  PayProofThemeExtension copyWith({
    Color? sandboxAccent,
    Color? sandboxContainer,
  }) {
    return PayProofThemeExtension(
      sandboxAccent: sandboxAccent ?? this.sandboxAccent,
      sandboxContainer: sandboxContainer ?? this.sandboxContainer,
    );
  }

  @override
  PayProofThemeExtension lerp(
    ThemeExtension<PayProofThemeExtension>? other,
    double t,
  ) {
    if (other is! PayProofThemeExtension) return this;
    return PayProofThemeExtension(
      sandboxAccent: Color.lerp(sandboxAccent, other.sandboxAccent, t)!,
      sandboxContainer: Color.lerp(sandboxContainer, other.sandboxContainer, t)!,
    );
  }

  static PayProofThemeExtension of(BuildContext context) {
    return Theme.of(context).extension<PayProofThemeExtension>()!;
  }
}

/// Light theme
final ThemeData payproofLightTheme = ThemeData(
  useMaterial3: true,
  brightness: Brightness.light,
  colorScheme: ColorScheme.fromSeed(
    seedColor: PayProofTokens.primary,
    brightness: Brightness.light,
    primary: PayProofTokens.primary,
    secondary: PayProofTokens.accent,
    surface: PayProofTokens.card,
    background: PayProofTokens.bg,
    error: PayProofTokens.danger,
    onPrimary: Colors.white,
    onSecondary: Colors.white,
    onSurface: PayProofTokens.text,
    onBackground: PayProofTokens.text,
    onError: Colors.white,
  ),
  scaffoldBackgroundColor: PayProofTokens.bg,
  cardColor: PayProofTokens.card,
  dividerColor: PayProofTokens.border,
  extensions: const [PayProofThemeExtension()],
  inputDecorationTheme: InputDecorationTheme(
    filled: true,
    fillColor: PayProofTokens.card,
    border: OutlineInputBorder(
      borderRadius: BorderRadius.circular(PayProofTokens.radiusSm),
      borderSide: BorderSide(color: PayProofTokens.border),
    ),
    focusedBorder: OutlineInputBorder(
      borderRadius: BorderRadius.circular(PayProofTokens.radiusSm),
      borderSide: BorderSide(color: PayProofTokens.primary, width: 2),
    ),
    enabledBorder: OutlineInputBorder(
      borderRadius: BorderRadius.circular(PayProofTokens.radiusSm),
      borderSide: BorderSide(color: PayProofTokens.border),
    ),
    errorBorder: OutlineInputBorder(
      borderRadius: BorderRadius.circular(PayProofTokens.radiusSm),
      borderSide: BorderSide(color: PayProofTokens.danger),
    ),
    contentPadding: const EdgeInsets.all(16),
  ),
  elevatedButtonTheme: ElevatedButtonThemeData(
    style: ElevatedButton.styleFrom(
      backgroundColor: PayProofTokens.primary,
      foregroundColor: Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(PayProofTokens.radiusSm),
      ),
      padding: const EdgeInsets.symmetric(vertical: 16),
    ),
  ),
  outlinedButtonTheme: OutlinedButtonThemeData(
    style: OutlinedButton.styleFrom(
      foregroundColor: PayProofTokens.primary,
      side: BorderSide(color: PayProofTokens.primary),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(PayProofTokens.radiusSm),
      ),
      padding: const EdgeInsets.symmetric(vertical: 16),
    ),
  ),
  textTheme: const TextTheme(
    displayLarge: TextStyle(
      fontSize: PayProofTokens.displaySize,
      fontWeight: FontWeight.w700,
      color: PayProofTokens.text,
    ),
    headlineMedium: TextStyle(
      fontSize: PayProofTokens.h1Size,
      fontWeight: FontWeight.w600,
      color: PayProofTokens.text,
    ),
    headlineSmall: TextStyle(
      fontSize: PayProofTokens.h2Size,
      fontWeight: FontWeight.w600,
      color: PayProofTokens.text,
    ),
    bodyLarge: TextStyle(
      fontSize: PayProofTokens.bodySize,
      fontWeight: FontWeight.normal,
      color: PayProofTokens.text,
    ),
    bodyMedium: TextStyle(
      fontSize: PayProofTokens.bodySize,
      fontWeight: FontWeight.normal,
      color: PayProofTokens.text2,
    ),
    labelSmall: TextStyle(
      fontSize: PayProofTokens.captionSize,
      fontWeight: FontWeight.normal,
      color: PayProofTokens.text2,
    ),
  ),
);

/// Dark theme derived from navy palette
final ThemeData payproofDarkTheme = ThemeData(
  useMaterial3: true,
  brightness: Brightness.dark,
  colorScheme: ColorScheme.fromSeed(
    seedColor: PayProofTokens.primary,
    brightness: Brightness.dark,
    primary: PayProofTokens.primary,
    secondary: PayProofTokens.accent,
    surface: PayProofTokens.slateDark,
    background: PayProofTokens.navy,
    error: PayProofTokens.danger,
    onPrimary: Colors.white,
    onSecondary: Colors.white,
    onSurface: PayProofTokens.text,
    onBackground: Colors.white,
    onError: Colors.white,
  ),
  scaffoldBackgroundColor: PayProofTokens.navy,
  cardColor: PayProofTokens.slateDark,
  dividerColor: PayProofTokens.border,
  extensions: const [PayProofThemeExtension()],
);
