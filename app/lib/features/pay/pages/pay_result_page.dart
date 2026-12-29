import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Pay result screen — animated check mark (draw-on 300ms)
class PayResultPage extends StatefulWidget {
  const PayResultPage({super.key});

  @override
  State<PayResultPage> createState() => _PayResultPageState();
}

class _PayResultPageState extends State<PayResultPage>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _drawAnimation;
  bool _showSuccess = true;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      duration: const Duration(milliseconds: 300),
      vsync: this,
    );
    _drawAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
    );
    _controller.forward();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      body: SafeArea(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            // Animated check mark
            AnimatedBuilder(
              animation: _drawAnimation,
              builder: (context, child) {
                return CustomPaint(
                  size: const Size(120, 120),
                  painter: _CheckMarkPainter(_drawAnimation.value),
                );
              },
            ),
            const SizedBox(height: 24),
            Text(
              _showSuccess ? 'Payment Successful' : 'Payment Failed',
              style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                    color: _showSuccess ? tokens.success : tokens.danger,
                    fontWeight: FontWeight.w600,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              'Rs. 500.00 to Rahul Demo',
              style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                    color: tokens.text2,
                    fontFamily: 'monospace',
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              'Ref: SBX4821937',
              style: TextStyle(fontSize: 12, color: tokens.text2),
            ),
            const SizedBox(height: 40),
            SizedBox(
              width: double.infinity,
              child: OutlinedButton(
                onPressed: () {},
                style: OutlinedButton.styleFrom(
                  foregroundColor: tokens.primary,
                  side: BorderSide(color: tokens.primary),
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: const Text('View Receipt'),
              ),
            ),
            const SizedBox(height: 12),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () => context.go('/home'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: tokens.primary,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: const Text('Done'),
              ),
            ),
            const SizedBox(height: 24),
            const Text(
              'DEMO · NO REAL MONEY',
              textAlign: TextAlign.center,
              style: TextStyle(
                color: Color(0xFF4338CA),
                fontWeight: FontWeight.bold,
                fontSize: 12,
              ),
            ),
            const SizedBox(height: 16),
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

class _CheckMarkPainter extends CustomPainter {
  final double progress;

  _CheckMarkPainter(this.progress);

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = const Color(0xFF16A34A)
      ..strokeWidth = 8
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;

    final center = size.center(Offset.zero);
    final checkStart = Offset(center.dx - 25, center.dy + 5);
    final checkMid = Offset(center.dx - 5, center.dy + 25);
    final checkEnd = Offset(center.dx + 30, center.dy - 25);

    final path = Path()
      ..moveTo(checkStart.dx, checkStart.dy)
      ..lineTo(checkMid.dx, checkMid.dy)
      ..lineTo(checkEnd.dx, checkEnd.dy);

    final metric = path.computeMetrics().first;
    final extract = metric.extractPath(0.0, metric.length * progress);

    canvas.drawPath(extract, paint);

    // Draw circle background
    final circlePaint = Paint()
      ..color = const Color(0xFF16A34A).withOpacity(0.2)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;
    canvas.drawCircle(center, 50, circlePaint);
  }

  @override
  bool shouldRepaint(covariant _CheckMarkPainter old) => old.progress != progress;
}
