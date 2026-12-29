import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Pay flow Step 4 — Custom PIN keypad with masked dots
class PayPinPage extends StatefulWidget {
  const PayPinPage({super.key});

  @override
  State<PayPinPage> createState() => _PayPinPageState();
}

class _PayPinPageState extends State<PayPinPage> {
  final List<String> _digits = List.filled(4, '');
  bool _submitted = false;
  bool _loading = false;
  int _attempts = 0;

  void _addDigit(String digit) {
    final emptyIndex = _digits.indexWhere((d) => d.isEmpty);
    if (emptyIndex != -1) {
      setState(() => _digits[emptyIndex] = digit);
      if (_digits.every((d) => d.isNotEmpty)) {
        _submitPin();
      }
    }
  }

  void _deleteDigit() {
    final lastFilledIndex = _digits.lastIndexWhere((d) => d.isNotEmpty);
    if (lastFilledIndex != -1) {
      setState(() => _digits[lastFilledIndex] = '');
    }
  }

  void _submitPin() {
    if (_loading) return;
    setState(() {
      _loading = true;
      _attempts++;
    });
    // Simulate PIN verification
    Future.delayed(const Duration(seconds: 1), () {
      if (mounted) {
        setState(() => _submitted = true);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      appBar: AppBar(
        title: const Text('Enter PIN'),
        backgroundColor: Colors.transparent,
        elevation: 0,
        leading: BackButton(onPressed: () => context.pop()),
      ),
      body: Padding(
        padding: const EdgeInsets.all(tokens.space6),
        child: Column(
          children: [
            const SizedBox(height: 40),
            Text(
              'Enter your PayProof PIN',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              '4-digit PIN to authorize this payment',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: tokens.text2,
                  ),
            ),
            const SizedBox(height: 40),
            // PIN dots
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: List.generate(4, (index) {
                return AnimatedContainer(
                  duration: const Duration(milliseconds: 150),
                  width: 24,
                  height: 24,
                  margin: const EdgeInsets.symmetric(horizontal: 8),
                  decoration: BoxDecoration(
                    color: _digits[index].isNotEmpty
                        ? tokens.primary
                        : tokens.border.withOpacity(0.3),
                    shape: BoxShape.circle,
                  ),
                );
              }),
            ),
            if (_attempts > 0)
              Padding(
                padding: const EdgeInsets.only(top: 16),
                child: Text(
                  'Attempt $_attempts',
                  style: TextStyle(fontSize: 12, color: tokens.text2),
                ),
              ),
            const Spacer(),
            // Keypad
            Column(
              children: [
                for (var row in [
                  ['1', '2', '3'],
                  ['4', '5', '6'],
                  ['7', '8', '9'],
                  ['', '0', ''],
                ])
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: row.map((d) {
                      if (d.isEmpty) {
                        return const SizedBox(width: 70, height: 70);
                      }
                      return SizedBox(
                        width: 70,
                        height: 70,
                        child: ElevatedButton(
                          onPressed: _loading ? null : () => _addDigit(d),
                          style: ElevatedButton.styleFrom(
                            backgroundColor: tokens.card,
                            foregroundColor: tokens.text,
                            shape: const CircleBorder(),
                            padding: const EdgeInsets.all(20),
                          ),
                          child: Text(d, style: const TextStyle(fontSize: 24)),
                        ),
                      );
                    }).toList(),
                  ),
                const SizedBox(height: 8),
                SizedBox(
                  width: 70,
                  height: 70,
                  child: ElevatedButton(
                    onPressed: _deleteDigit,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: tokens.card,
                      foregroundColor: tokens.text,
                      shape: const CircleBorder(),
                      padding: const EdgeInsets.all(20),
                    ),
                    child: const Icon(Icons.backspace),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 32),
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
