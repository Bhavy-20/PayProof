import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Device integrity — Play Integrity behind feature flag (dev: disabled)
class IntegrityPage extends StatefulWidget {
  const IntegrityPage({super.key});

  @override
  State<IntegrityPage> createState() => _IntegrityPageState();
}

class _IntegrityPageState extends State<IntegrityPage> {
  bool _checked = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: PayProofTokens.bg,
      appBar: AppBar(
        title: const Text('Device Integrity'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: Padding(
        padding: const EdgeInsets.all(PayProofTokens.space6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Device integrity check',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              'Verifying your device is secure before continuing',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: PayProofTokens.text2,
                  ),
            ),
            const SizedBox(height: 32),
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
                    const Icon(Icons.security, color: Color(0xFF101828), size: 32),
                    const SizedBox(height: 8),
                    Text(
                      _checked ? 'Device verified' : 'Tap to check integrity',
                      style: TextStyle(
                        color: _checked ? const Color(0xFF16A34A) : PayProofTokens.text2,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            const Text(
              'DEV MODE: Play Integrity disabled behind feature flag',
              style: TextStyle(fontSize: 12, color: PayProofTokens.text2),
            ),
            const SizedBox(height: 24),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: !_checked ? null : () => context.go('/otp'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: _checked ? PayProofTokens.primary : PayProofTokens.border,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: const Text('Continue'),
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
