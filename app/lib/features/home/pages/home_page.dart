import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';
import 'package:payproof/app/core/providers/app_providers.dart';
import 'package:payproof/app/core/theme/theme_provider.dart';

/// Home screen — Navy hero card with balance, quick actions, protection status, recent activity
class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  double _balance = 10000.00;
  bool _showBalance = true;
  bool _showActions = true;

  @override
  void initState() {
    super.initState();
    // Listen to sandbox balance changes
    ever(sandboxBalanceProvider, (balance) {
      if (mounted) {
        setState(() => _balance = balance);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final tokens = PayProofTokens;
    final ext = PayProofThemeExtension.of(context);

    return Scaffold(
      extendBody: true,
      body: CustomScrollView(
        slivers: [
          // Navy hero card with balance
          SliverAppBar(
            expandedHeight: 200,
            floating: false,
            pinned: true,
            backgroundColor: tokens.navy,
            foregroundColor: Colors.white,
            title: const Text('PayProof'),
            actions: [
              IconButton(
                icon: Icon(_showBalance ? Icons.visibility_off : Icons.visibility),
                tooltip: _showBalance ? 'Hide balance' : 'Show balance',
                onPressed: () => setState(() => _showBalance = !_showBalance),
              ),
            ],
            flexibleSpace: Padding(
              padding: const EdgeInsets.all(tokens.space6),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisAlignment: MainAxisAlignment.end,
                children: [
                  Text(
                    'Demo Account',
                    style: theme.textTheme.labelMedium?.copyWith(
                          color: tokens.text2,
                        ),
                  ),
                  const SizedBox(height: 4),
                  if (_showBalance)
                    Text(
                      'Rs. 10,000.00',
                      style: theme.textTheme.displayMedium?.copyWith(
                            color: tokens.success,
                            fontFamily: 'monospace',
                          ),
                    )
                  else
                    const Text('Rs. XXXX.XX'),
                  const Spacer(),
                  _BalanceToggleButton(
                    showBalance: _showBalance,
                    onToggle: (value) => setState(() => _showBalance = value),
                  ),
                ],
              ),
            ),
          ),

          // Protection status card
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.all(tokens.space4),
              child: Card(
                color: tokens.card,
                elevation: 1,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(tokens.radiusMd),
                ),
                child: Padding(
                  padding: const EdgeInsets.all(tokens.space4),
                  child: Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.all(8),
                        decoration: BoxDecoration(
                          color: tokens.success.withOpacity(0.1),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: const Icon(
                          Icons.shield,
                          color: tokens.success,
                          size: 24,
                        ),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Protection status',
                              style: theme.textTheme.titleMedium,
                            ),
                            const Text(
                              'No threats today',
                              style: TextStyle(color: tokens.text2, fontSize: 12),
                            ),
                          ],
                        ),
                      ),
                      Container(
                        padding: const EdgeInsets.all(4),
                        decoration: BoxDecoration(
                          color: tokens.sandboxContainer,
                          borderRadius: BorderRadius.circular(6),
                        ),
                        child: const Text(
                          'DEMO',
                          style: TextStyle(
                            color: Color(0xFF4338CA),
                            fontSize: 10,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),

          // Quick actions row
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.all(tokens.space4),
              child: Row(
                children: [
                  _QuickActionIcon(
                    icon: Icons.qr_code_scanner,
                    label: 'Scan',
                    onTap: () => context.push('/pay/payee'),
                    color: tokens.primary,
                  ),
                  const SizedBox(width: 8),
                  _QuickActionIcon(
                    Icons.money,
                    label: 'Pay',
                    onTap: () => context.push('/pay/amount'),
                    color: tokens.accent,
                  ),
                  const SizedBox(width: 8),
                  _QuickActionIcon(
                    Icons.receipt,
                    label: 'Receive',
                    onTap: () {},
                    color: tokens.warning,
                  ),
                  const SizedBox(width: 8),
                  _QuickActionIcon(
                    Icons.list_alt,
                    label: 'Check link',
                    onTap: () => context.push('/analysis'),
                    color: tokens.text2,
                  ),
                ],
              ),
            ),
          ),

          // Recent activity
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.all(tokens.space4),
              child: Card(
                color: tokens.card,
                elevation: 1,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(tokens.radiusMd),
                ),
                child: Padding(
                  padding: const EdgeInsets.all(tokens.space4),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(
                            'Recent activity',
                            style: theme.textTheme.titleMedium,
                          ),
                          const Text(
                            'See all',
                            style: TextStyle(color: tokens.primary, fontSize: 12),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      _RecentActivityTile(
                        avatar: 'A',
                        name: 'Asha Demo',
                        time: '2h',
                        amount: '+Rs. 500.00',
                        isCredit: true,
                        verdict: 'Safe',
                      ),
                      _RecentActivityTile(
                        avatar: 'R',
                        name: 'Rahul Demo',
                        time: '5h',
                        amount: '-Rs. 200.00',
                        isCredit: false,
                        verdict: 'YELLOW',
                      ),
                      _RecentActivityTile(
                        avatar: 'M',
                        name: 'Merchant QR',
                        time: '1d',
                        amount: '+Rs. 1,000.00',
                        isCredit: true,
                        verdict: 'GREEN',
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selected_icon: Icon(Icons.home),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.payment_outlined),
            selected_icon: Icon(Icons.payment),
            label: 'Pay',
          ),
          NavigationDestination(
            icon: Icon(Icons.message_outlined),
            selected_icon: Icon(Icons.message),
            label: 'Messages',
          ),
          NavigationDestination(
            icon: Icon(Icons.person_outlined),
            selected_icon: Icon(Icons.person),
            label: 'Profile',
          ),
        ],
        onDestinationSelected: (index) {
          switch (index) {
            case 0:
              // Already on home
              break;
            case 1:
              context.push('/pay/amount');
              break;
            case 2:
              context.push('/messages');
              break;
            case 3:
              context.push('/settings');
              break;
          }
        },
        selectedIndex: 0,
      ),
    );
  }
}

class _BalanceToggleButton extends StatelessWidget {
  final bool showBalance;
  final Function(bool) onToggle;

  const _BalanceToggleButton({
    required this.showBalance,
    required this.onToggle,
  });

  @override
  Widget build(BuildContext context) {
    return TextButton(
      onPressed: () => onToggle(!showBalance),
      child: Text(
        showBalance ? 'Hide amount' : 'Show amount',
        style: const TextStyle(color: Color(0xFF64748B), fontSize: 12),
      ),
    );
  }
}

class _QuickActionIcon extends StatelessWidget {
  final IconData icon;
  final String label;
  final VoidCallback onTap;
  final Color color;

  const _QuickActionIcon({
    required this.icon,
    required this.label,
    required this.onTap,
    required this.color,
  });

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(PayProofTokens.radiusMd),
        child: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: Colors.transparent,
            border: Border.all(color: color.withOpacity(0.2)),
            borderRadius: BorderRadius.circular(PayProofTokens.radiusMd),
          ),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(icon, color: color, size: 28),
              const SizedBox(height: 4),
              Text(
                label,
                style: TextStyle(
                  fontSize: 11,
                  color: color,
                  fontWeight: FontWeight.w500,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _RecentActivityTile extends StatelessWidget {
  final String avatar;
  final String name;
  final String time;
  final String amount;
  final bool isCredit;
  final String verdict;

  const _RecentActivityTile({
    required this.avatar,
    required this.name,
    required this.time,
    required this.amount,
    required this.isCredit,
    required this.verdict,
  });

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;
    final color = isCredit ? tokens.success : tokens.danger;

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: tokens.card,
        borderRadius: BorderRadius.circular(tokens.radiusMd),
        border: Border(color: tokens.border),
      ),
      Row(
        children: [
          CircleAvatar(
            backgroundColor: color.withOpacity(0.1),
            child: Text(avatar, style: TextStyle(color: color)),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(name, style: const TextStyle(fontSize: 12)),
                Text(time, style: TextStyle(fontSize: 10, color: tokens.text2)),
              ],
            ),
          ),
          Column(
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Text(
                amount,
                style: TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w500,
                  color: color,
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                decoration: BoxDecoration(
                  color: color.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  verdict,
                  style: TextStyle(
                    fontSize: 8,
                    fontWeight: FontWeight.bold,
                    color: color,
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
