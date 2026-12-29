import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Pay flow Step 1 — Payee entry
class PayStep1Page extends StatefulWidget {
  const PayStep1Page({super.key});

  @override
  State<PayStep1Page> createState() => _PayStep1PageState();
}

class _PayStep1PageState extends State<PayStep1Page> {
  String _payeeInput = '';
  String? _selectedPayee;

  final List<Map<String, String>> _demoContacts = [
    {'name': 'Asha Demo', 'upi': 'asha@payproof-demo', 'avatar': 'A'},
    {'name': 'Rahul Demo', 'upi': 'rahul@payproof-demo', 'avatar': 'R'},
    {'name': 'Merchant Store', 'upi': 'merchant@payproof-demo', 'avatar': 'M'},
  ];

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      appBar: AppBar(
        title: const Text('Pay'),
        backgroundColor: Colors.transparent,
        elevation: 0,
        leading: BackButton(onPressed: () => context.pop()),
      ),
      body: Padding(
        padding: const EdgeInsets.all(tokens.space6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Who are you paying?',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              'Enter a UPI ID, select a contact, or scan a QR',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: tokens.text2,
                  ),
            ),
            const SizedBox(height: 24),
            TextField(
              onChanged: (v) => setState(() => _payeeInput = v),
              keyboardType: TextInputType.text,
              decoration: InputDecoration(
                hintText: 'name@payproof-demo',
                labelText: 'UPI ID',
                prefixText: '',
                prefixIcon: const Icon(Icons.person_outline),
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(tokens.radiusSm),
                  borderSide: BorderSide(color: tokens.border),
                ),
                focusedBorder: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(tokens.radiusSm),
                  borderSide: BorderSide(color: tokens.primary, width: 2),
                ),
                filled: true,
                fillColor: tokens.card,
              ),
            ),
            const SizedBox(height: 24),
            const Text(
              'Recent contacts',
              style: TextStyle(fontWeight: FontWeight.w500),
            ),
            const SizedBox(height: 12),
            ..._demoContacts.map((c) {
              return ListTile(
                leading: CircleAvatar(
                  backgroundColor: tokens.primary.withOpacity(0.1),
                  child: Text(c['avatar']!, style: TextStyle(color: tokens.primary)),
                ),
                title: Text(c['name']!),
                subtitle: Text(c['upi']!),
                trailing: const Icon(Icons.chevron_right),
                onTap: () {
                  setState(() {
                    _payeeInput = c['upi']!;
                    _selectedPayee = c['name'];
                  });
                },
              );
            }).toList(),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _payeeInput.isNotEmpty
                    ? () => context.push('/pay/amount')
                    : null,
                style: ElevatedButton.styleFrom(
                  backgroundColor: tokens.primary,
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
