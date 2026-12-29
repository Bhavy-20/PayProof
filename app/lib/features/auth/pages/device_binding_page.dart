import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Device binding page — EC key pair in Android Keystore
class DeviceBindingPage extends StatefulWidget {
  const DeviceBindingPage({super.key});

  @override
  State<DeviceBindingPage> createState() => _DeviceBindingPageState();
}

class _DeviceBindingPageState extends State<DeviceBindingPage> {
  bool _binding = false;
  bool _bound = false;

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      appBar: AppBar(
        title: const Text('Bind Device'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: Padding(
        padding: const EdgeInsets.all(PayProofTokens.space6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Bind this device',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              'A secure key is stored in your device\'s keystore for authentication',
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
                    const Icon(Icons.vpn_key, color: Color(0xFF101828), size: 32),
                    const SizedBox(height: 8),
                    Text(
                      _bound ? 'Device bound' : 'Tap to bind device',
                      style: TextStyle(
                        color: _bound ? const Color(0xFF16A34A) : tokens.text2,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            const Text(
              'DEV MODE: Android Keystore simulation',
              style: TextStyle(fontSize: 12, color: tokens.text2),
            ),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _binding || _bound ? null : () async {
                  setState(() => _binding = true);
                  await Future.delayed(const Duration(seconds: 1));
                  if (mounted) setState(() { _bound = true; _binding = false; });
                },
                style: ElevatedButton.styleFrom(
                  backgroundColor: _bound ? tokens.primary : tokens.border,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: _binding
                    ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2))
                    : const Text('Bind Device'),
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
