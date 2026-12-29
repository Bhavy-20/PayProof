import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Pay flow Step 2 — Amount input with quick-amount chips
class PayStep2Page extends StatefulWidget {
  const PayStep2Page({super.key});

  @override
  State<PayStep2Page> createState() => _PayStep2PageState();
}

class _PayStep2PageState extends State<PayStep2Page> {
  String _amountInput = '';

  void _addChip(String amount) {
    setState(() => _amountInput = amount);
  }

  void _addDigit(String digit) {
    if (_amountInput == '0.00' || _amountInput.isEmpty) {
      setState(() => _amountInput = '$digit.00');
    } else if (_amountInput.contains('.')) {
      setState(() => _amountInput = _amountInput.replaceFirst('.', '') + digit);
    } else {
      setState(() => _amountInput = _amountInput + digit);
    }
  }

  void _deleteDigit() {
    if (_amountInput.isNotEmpty && _amountInput != '0.00') {
      setState(() => _amountInput = '0.00');
    }
  }

  double get _parsedAmount {
    try {
      return double.tryParse(_amountInput.replaceAll(',', '')) ?? 0.0;
    } catch (_) {
      return 0.0;
    }
  }

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      appBar: AppBar(
        title: const Text('Enter Amount'),
        backgroundColor: Colors.transparent,
        elevation: 0,
        leading: BackButton(onPressed: () => context.pop()),
      ),
      body: Padding(
        padding: const EdgeInsets.all(tokens.space6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Spacer(),
            Text(
              'Amount',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            TextField(
              onChanged: (v) => setState(() => _amountInput = v),
              keyboardType: TextInputType.number,
              style: const TextStyle(
                fontSize: 48,
                fontWeight: FontWeight.w700,
                fontFamily: 'monospace',
              ),
              textAlign: TextAlign.left,
              decoration: InputDecoration(
                prefixText: 'Rs. ',
                prefixStyle: const TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.w600,
                  color: Color(0xFF64748B),
                ),
                border: InputBorder.none,
                enabledBorder: InputBorder.none,
                focusedBorder: InputBorder.none,
              ),
            ),
            const SizedBox(height: 12),
            const Divider(),
            const SizedBox(height: 24),
            const Text(
              'Quick amounts',
              style: TextStyle(fontWeight: FontWeight.w500),
            ),
            const SizedBox(height: 12),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: ['100', '500', '1000', '2500', '5000', '10000'].map((a) {
                return FilterChip(
                  label: Text('Rs. $a'),
                  selected: _amountInput == a,
                  onSelected: (_) => _addChip(a),
                  backgroundColor: tokens.card,
                  selectedColor: tokens.primary.withOpacity(0.1),
                  checkmarkColor: tokens.primary,
                );
              }).toList(),
            ),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _parsedAmount > 0 ? () => context.push('/pay/review') : null,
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
      bottomNavigationBar: Container(
        padding: const EdgeInsets.all(tokens.space4),
        color: tokens.card,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                for (var row in [
                  ['1', '2', '3'],
                  ['4', '5', '6'],
                  ['7', '8', '9'],
                  ['.', '0', ''],
                ])
                  ...row.map(
                    (d) => Expanded(
                      child: d.isEmpty
                          ? const SizedBox.shrink()
                          : Padding(
                              padding: const EdgeInsets.symmetric(horizontal: 4),
                              child: SizedBox(
                                height: 56,
                                child: ElevatedButton(
                                  onPressed: () => _addDigit(d),
                                  style: ElevatedButton.styleFrom(
                                    backgroundColor: tokens.card,
                                    foregroundColor: tokens.text,
                                    shape: RoundedRectangleBorder(
                                      borderRadius: BorderRadius.circular(tokens.radiusSm),
                                    ),
                                  ),
                                  child: Text(d),
                                ),
                              ),
                            ),
                  ),
              ),
            ),
            Row(
              children: [
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 4),
                    child: SizedBox(
                      height: 56,
                      child: ElevatedButton(
                        onPressed: _deleteDigit,
                        style: ElevatedButton.styleFrom(
                          backgroundColor: tokens.card,
                          foregroundColor: tokens.text,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(tokens.radiusSm),
                          ),
                        ),
                        child: const Icon(Icons.backspace),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
