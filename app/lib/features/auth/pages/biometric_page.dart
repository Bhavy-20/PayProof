import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Biometric page — fingerprint/face unlock
class BiometricPage extends StatefulWidget {
  const BiometricPage({super.key});

  @override
  State<BiometricPage> createState() => _BiometricPageState();
}

class _BiometricPageState extends State<BiometricPage> {
  bool _enrolled = false;
  bool _enabled = false;

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      appBar: AppBar(
        title: const Text('Biometric Lock'),
        backgroundColor: Colors.transparent,
        elevation: 0,
        leading: BackButton(onPressed: () => context.pop()),
      ),
      body: Padding(
        padding: const EdgeInsets.all(PayProofTokens.space6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Enable biometric authentication',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              'Use fingerprint or face to unlock PayProof',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: tokens.text2,
                  ),
            ),
            const SizedBox(height: 32),
            Container(
              width: double.infinity,
              height: 100,
              decoration: BoxDecoration(
                color: tokens.card,
                border: Border.all(color: tokens.border),
                borderRadius: BorderRadius.circular(tokens.radiusMd),
              ),
              child: Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.fingerprint, color: Color(0xFF101828), size: 32),
                    const SizedBox(height: 8),
                    Text(
                      _enrolled ? 'Biometric ready' : 'Tap to enroll biometric',
                      style: TextStyle(
                        color: _enrolled ? const Color(0xFF16A34A) : tokens.text2,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            const Text(
              'DEV MODE: local_auth simulation',
              style: TextStyle(fontSize: 12, color: tokens.text2),
            ),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _enrolled ? null : () async {
                  await Future.delayed(const Duration(seconds: 1));
                  if (mounted) setState(() => _enrolled = true);
                },
                style: ElevatedButton.styleFrom(
                  backgroundColor: _enrolled ? tokens.primary : tokens.border,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: _enrolled ? const Text('Enrolled') : const Text('Enroll Biometric'),
              ),
            ),
            const SizedBox(height: 16),
            ListTile(
              title: const Text('Require biometric on app open'),
              trailing: Switch(value: _enabled, onChanged: (v) => setState(() => _enabled = v)),
            ),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _enrolled ? () => context.go('/permissions') : null,
                style: ElevatedButton.styleFrom(
                  backgroundColor: _enrolled ? tokens.primary : tokens.border,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: const Text('Continue'),
              ),
            ),
            const SizedBox(height: 24),
            const Text(
              'PayProof is not a payment app and is not affiliated with NPCI or any bank.',
              textAlign: TextAlign.center,
              style: TextStyle(color: Color(0xFF94A3B8), fontSize: 12),
            ),
          ],
        ),
      ),
    );
  }
}
