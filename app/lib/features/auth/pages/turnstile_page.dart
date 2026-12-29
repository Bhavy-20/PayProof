import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Turnstile verification — Cloudflare test keys in dev mode
class TurnstilePage extends StatefulWidget {
  const TurnstilePage({super.key});

  @override
  State<TurnstilePage> createState() => _TurnstilePageState();
}

class _TurnstilePageState extends State<TurnstilePage> {
  bool _verified = false;
  bool _loading = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: PayProofTokens.bg,
      appBar: AppBar(
        title: const Text('Verify you are human'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: Padding(
        padding: const EdgeInsets.all(PayProofTokens.space6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Security verification',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              'Please complete the verification step to continue',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: PayProofTokens.text2,
                  ),
            ),
            const SizedBox(height: 32),
            // Turnstile widget (WebView-based in production, mocked here)
            Container(
              width: double.infinity,
              height: 100,
              decoration: BoxDecoration(
                color: PayProofTokens.card,
                border: Border.all(color: PayProofTokens.border),
                borderRadius: BorderRadius.circular(PayProofTokens.radiusMd),
              ),
              child: Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.verify, color: Color(0xFF101828), size: 32),
                    const SizedBox(height: 8),
                    Text(
                      _verified ? 'Verified ✓' : 'Tap to verify',
                      style: TextStyle(
                        color: _verified ? const Color(0xFF16A34A) : PayProofTokens.text2,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            const Text(
              'DEV MODE: Cloudflare Turnstile test keys — always passes',
              style: TextStyle(fontSize: 12, color: PayProofTokens.text2),
            ),
            const SizedBox(height: 24),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _loading || !_verified ? null : () => context.go('/integrity'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: _verified ? PayProofTokens.primary : PayProofTokens.border,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: _loading
                    ? const SizedBox(
                        height: 20,
                        width: 20,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : const Text('Continue'),
              ),
            ),
            const SizedBox(height: 16),
            const Text(
              'PayProof is not a payment app and is not affiliated with NPCI or any bank.',
              textAlign: TextAlign.center,
              style: TextStyle(color: Color(0xFF94A3B8), fontSize: 12),
            ),
            const SizedBox(height: 16),
          ],
        ),
      ),
    );
  }
}
