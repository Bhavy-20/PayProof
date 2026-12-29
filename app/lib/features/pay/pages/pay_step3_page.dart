import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Pay flow Step 3 — Review page with risk interstitial (before PIN)
class PayStep3Page extends StatefulWidget {
  const PayStep3Page({super.key});

  @override
  State<PayStep3Page> createState() => _PayStep3PageState();
}

class _PayStep3PageState extends State<PayStep3Page> {
  String _riskLevel = 'GREEN';
  String _riskTitle = 'Safe';
  String _riskSubtitle = 'This payment looks safe';
  Color _riskColor = const Color(0xFF16A34A);
  IconData _riskIcon = Icons.check_circle;

  @override
  void initState() {
    super.initState();
    _showRiskInterstitial();
  }

  void _showRiskInterstitial() {
    // Simulate risk engine check
    setState(() {
      _riskLevel = 'GREEN';
      _riskTitle = 'Safe';
      _riskSubtitle = 'This payment looks safe';
      _riskColor = const Color(0xFF16A34A);
      _riskIcon = Icons.check_circle;
    });
  }

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      appBar: AppBar(
        title: const Text('Review Payment'),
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
              'Review before paying',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              'Verify the amount and payee before entering your PIN',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: tokens.text2,
                  ),
            ),
            const SizedBox(height: 24),
            // Payee card
            Card(
              color: tokens.card,
              elevation: 1,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(tokens.radiusMd),
              ),
              child: ListTile(
                leading: CircleAvatar(
                  backgroundColor: tokens.primary.withOpacity(0.1),
                  child: const Text('R', style: TextStyle(color: tokens.primary)),
                ),
                title: const Text('Rahul Demo'),
                subtitle: Text('rahul@payproof-demo'),
                trailing: const Icon(Icons.chevron_right),
              ),
            ),
            const SizedBox(height: 16),
            // Amount card
            Card(
              color: tokens.card,
              elevation: 1,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(tokens.radiusMd),
              ),
              child: ListTile(
                title: const Text('Amount'),
                trailing: const Text(
                  'Rs. 500.00',
                  style: TextStyle(fontWeight: FontWeight.w600, fontSize: 18),
                ),
              ),
            ),
            const SizedBox(height: 16),
            // Risk check card
            Card(
              color: _riskColor.withOpacity(0.1),
              elevation: 0,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(tokens.radiusMd),
                side: BorderSide(color: _riskColor.withOpacity(0.3)),
              ),
              child: Padding(
                padding: const EdgeInsets.all(tokens.space4),
                child: Row(
                  children: [
                    Icon(_riskIcon, color: _riskColor, size: 32),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Text(
                                _riskTitle,
                                style: TextStyle(
                                  fontWeight: FontWeight.w600,
                                  color: _riskColor,
                                  fontSize: 16,
                                ),
                              ),
                              const SizedBox(width: 8),
                              Container(
                                padding: const EdgeInsets.symmetric(
                                  horizontal: 6,
                                  vertical: 2,
                                ),
                                decoration: BoxDecoration(
                                  color: _riskColor.withOpacity(0.2),
                                  borderRadius: BorderRadius.circular(8),
                                ),
                                child: Text(
                                  _riskLevel,
                                  style: TextStyle(
                                    fontSize: 10,
                                    fontWeight: FontWeight.bold,
                                    color: _riskColor,
                                  ),
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 4),
                          Text(
                            _riskSubtitle,
                            style: TextStyle(fontSize: 12, color: tokens.text2),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 32),
            const Text(
              'You will need to enter your UPI PIN to complete this payment.',
              style: TextStyle(fontSize: 12, color: tokens.text2),
            ),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () => context.push('/pay/pin'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: tokens.primary,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: const Text('Continue to PIN'),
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
