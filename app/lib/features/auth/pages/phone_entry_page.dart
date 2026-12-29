import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Phone entry — E.164 validation, +91 default, masked after entry
class PhoneEntryPage extends StatefulWidget {
  const PhoneEntryPage({super.key});

  @override
  State<PhoneEntryPage> createState() => _PhoneEntryPageState();
}

class _PhoneEntryPageState extends State<PhoneEntryPage> {
  String phone = '';
  String maskedPhone = '';
  bool showMasked = false;

  void _onChanged(String value) {
    final digits = value.replaceAll(RegExp(r'\D'), '');
    String normalized = digits;
    if (!digits.startsWith('91') && digits.length == 10) {
      normalized = '91$digits';
    }
    setState(() {
      phone = normalized;
      if (phone.length >= 12) {
        maskedPhone = '+${phone.substring(0, 3)} XXXX XX ${phone.substring(phone.length - 4)}';
        showMasked = true;
      } else {
        showMasked = false;
      }
    });
  }

  bool get isValid => phone.length == 12 && RegExp(r'^\+?91\d{10}$').hasMatch(phone);

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: PayProofTokens.bg,
      appBar: AppBar(
        title: const Text('Phone Number'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: Padding(
        padding: const EdgeInsets.all(PayProofTokens.space6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Enter your phone number',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              'We\'ll send a 6-digit OTP to verify your number',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: PayProofTokens.text2,
                  ),
            ),
            const SizedBox(height: 32),
            Row(
              children: [
                const SizedBox(width: 16),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                  decoration: BoxDecoration(
                    color: PayProofTokens.card,
                    border: Border.all(color: PayProofTokens.border),
                    borderRadius: BorderRadius.circular(PayProofTokens.radiusSm),
                  ),
                  child: const Text(
                    '+91',
                    style: TextStyle(fontSize: 16, fontWeight: FontWeight.w500),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: TextField(
                    onChanged: _onChanged,
                    keyboardType: TextInputType.phone,
                    maxLength: 10,
                    decoration: InputDecoration(
                      hintText: 'Enter 10-digit mobile number',
                      counterText: '',
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(PayProofTokens.radiusSm),
                        borderSide: BorderSide.none,
                      ),
                      filled: true,
                      fillColor: PayProofTokens.card,
                    ),
                  ),
                ),
              ],
            ),
            if (showMasked) ...[
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: PayProofTokens.primaryBg,
                  borderRadius: BorderRadius.circular(PayProofTokens.radiusSm),
                  border: Border.all(color: PayProofTokens.primary.withOpacity(0.3)),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.phone, color: PayProofTokens.primary, size: 20),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        maskedPhone,
                        style: const TextStyle(fontSize: 14, fontFamily: 'monospace'),
                      ),
                    ),
                  ],
                ),
              ),
            ],
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: isValid ? () => context.go('/turnstile') : null,
                style: ElevatedButton.styleFrom(
                  backgroundColor: isValid ? PayProofTokens.primary : PayProofTokens.border,
                  foregroundColor: Colors.white,
                  disabledBackgroundColor: PayProofTokens.border,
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
