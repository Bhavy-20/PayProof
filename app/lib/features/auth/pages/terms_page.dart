import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Terms and Privacy consent page
class TermsPage extends StatelessWidget {
  const TermsPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: PayProofTokens.bg,
      appBar: AppBar(
        title: const Text('Terms & Privacy'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: Padding(
        padding: const EdgeInsets.all(PayProofTokens.space6),
        child: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Terms of Service',
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 16),
              _buildTerm(
                '1. PayProof is not a payment app and is not affiliated with NPCI or any bank.',
                context,
              ),
              _buildTerm(
                '2. The app only verifies and warns about UPI payments; it never initiates or moves real money.',
                context,
              ),
              _buildTerm(
                '3. The SANDBOX mode uses virtual money only for demonstration purposes.',
                context,
              ),
              _buildTerm(
                '4. Users must use real UPI apps (PhonePe, Google Pay, Paytm, etc.) for actual payments.',
                context,
              ),
              const SizedBox(height: 32),
              Text(
                'Privacy Policy',
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 16),
              _buildTerm(
                '1. Phone numbers are encrypted at rest with salted hashes for lookups.',
                context,
              ),
              _buildTerm(
                '2. No Aadhaar, PAN, or government IDs are collected.',
                context,
              ),
              _buildTerm(
                '3. Users can delete their account and all associated data at any time.',
                context,
              ),
              _buildTerm(
                '4. The app follows India\'s DPDP Act principles for data protection.',
                context,
              ),
              const SizedBox(height: 40),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: () => context.go('/phone'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: PayProofTokens.primary,
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(vertical: 16),
                  ),
                  child: const Text('I Agree & Continue'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildTerm(String text, BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            margin: const EdgeInsets.only(right: 8),
            child: const Icon(Icons.check_circle, color: Color(0xFF16A34A), size: 20),
          ),
          Expanded(
            child: Text(
              text,
              style: Theme.of(context).textTheme.bodyMedium,
            ),
          ),
        ],
      ),
    );
  }
}
