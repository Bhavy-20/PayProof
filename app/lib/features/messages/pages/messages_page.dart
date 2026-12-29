import 'package:flutter/material.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Messages screen — SMS-style conversation list with bubbles, unread dots, DEMO ribbon
class MessagesPage extends StatefulWidget {
  const MessagesPage({super.key});

  @override
  State<MessagesPage> createState() => _MessagesPageState();
}

class _MessagesPageState extends State<MessagesPage> {
  final List<Map<String, dynamic>> _messages = [
    {
      'title': 'DEMO BANK',
      'subtitle': 'Rs 500.00 credited to a/c XXXX5678',
      'time': '14:32',
      'unread': true,
      'isDemo': true,
    },
    {
      'title': 'DEMO BANK',
      'subtitle': 'Rs 500.00 debited from a/c XXXX1234',
      'time': '14:32',
      'unread': true,
      'isDemo': true,
    },
    {
      'title': 'DEMO BANK',
      'subtitle': 'Payment received from Rahul Demo',
      'time': '2h ago',
      'unread': false,
      'isDemo': true,
    },
    {
      'title': 'System Alert',
      'subtitle': 'New device login detected',
      'time': '1d ago',
      'unread': false,
      'isDemo': false,
    },
  ];

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      appBar: AppBar(
        title: const Text('Messages'),
        backgroundColor: Colors.transparent,
        elevation: 0,
        actions: [
          IconButton(
            icon: const Icon(Icons.delete_outline),
            onPressed: () {},
            tooltip: 'Clear all',
          ),
        ],
      ),
      body: ListView.builder(
        itemCount: _messages.length,
        itemBuilder: (context, index) {
          final msg = _messages[index];
          return _MessageTile(
            title: msg['title'],
            subtitle: msg['subtitle'],
            time: msg['time'],
            unread: msg['unread'],
            isDemo: msg['isDemo'],
          );
        },
      ),
    );
  }
}

class _MessageTile extends StatelessWidget {
  final String title;
  final String subtitle;
  final String time;
  final bool unread;
  final bool isDemo;

  const _MessageTile({
    required this.title,
    required this.subtitle,
    required this.time,
    required this.unread,
    required this.isDemo,
  });

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Container(
      decoration: BoxDecoration(
        color: tokens.card,
        border: Border(bottom: BorderSide(color: tokens.border)),
      ),
      child: ListTile(
        contentPadding: const EdgeInsets.all(16),
        leading: Stack(
          children: [
            CircleAvatar(
              backgroundColor: tokens.primary.withOpacity(0.1),
              child: const Icon(Icons.account_balance, color: tokens.primary, size: 20),
            ),
            if (isDemo)
              Positioned(
                top: 0,
                right: 0,
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 1),
                  decoration: BoxDecoration(
                    color: const Color(0xFF4338CA),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: const Text(
                    'DEMO',
                    style: TextStyle(color: Colors.white, fontSize: 8, fontWeight: FontWeight.bold),
                  ),
                ),
              ),
          ],
        ),
        title: Text(
          title,
          style: const TextStyle(fontWeight: FontWeight.w500),
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(subtitle, style: const TextStyle(fontSize: 13)),
            const SizedBox(height: 4),
            Text(
              'DEMO - NO REAL MONEY',
              style: TextStyle(
                fontSize: 10,
                color: const Color(0xFF4338CA),
                fontWeight: FontWeight.bold,
              ),
            ),
          ],
        ),
        trailing: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            Text(
              time,
              style: TextStyle(fontSize: 11, color: tokens.text2),
            ),
            if (unread) ...[
              const SizedBox(height: 4),
              Container(
                width: 6,
                height: 6,
                decoration: BoxDecoration(
                  color: tokens.primary,
                  shape: BoxShape.circle,
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
