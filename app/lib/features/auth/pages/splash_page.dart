import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Splash screen — PayProof branding, DEMO banner, "not a payment app" notice
class SplashPage extends StatelessWidget {
  const SplashPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: PayProofTokens.navy,
      body: SafeArea(
        child: Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(
                Icons.shield,
                size: 80,
                color: PayProofTokens.accent,
              ),
              const SizedBox(height: 24),
              Text(
                'PayProof',
                style: Theme.of(context).textTheme.displayLarge?.copyWith(
                      color: Colors.white,
                      fontWeight: FontWeight.w700,
                    ),
              ),
              const SizedBox(height: 12),
              Text(
                'Verify before you trust.',
                style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                      color: PayProofTokens.text2,
                    ),
              ),
              const SizedBox(height: 40),
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: PayProofTokens.sandboxContainer.withOpacity(0.3),
                  borderRadius: BorderRadius.circular(PayProofTokens.radiusMd),
                  border: Border.all(color: PayProofTokens.sandboxAccent.withOpacity(0.5)),
                ),
                child: const Text(
                  'SANDBOX · NO REAL MONEY',
                  style: TextStyle(
                    color: Color(0xFF4338CA),
                    fontWeight: FontWeight.w600,
                    fontSize: 12,
                  ),
                ),
              ),
              const SizedBox(height: 40),
              const Text(
                'PayProof is not a payment app and is not affiliated with NPCI or any bank.',
                textAlign: TextAlign.center,
                style: TextStyle(
                  color: Color(0xFF94A3B8),
                  fontSize: 12,
                ),
              ),
              const SizedBox(height: 40),
              ElevatedButton(
                onPressed: () => context.go('/language'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: PayProofTokens.accent,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 16),
                ),
                child: const Text('Get Started'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
