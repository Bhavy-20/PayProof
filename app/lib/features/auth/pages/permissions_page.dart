import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';

/// Permissions page — optional permissions each explained
class PermissionsPage extends StatefulWidget {
  const PermissionsPage({super.key});

  @override
  State<PermissionsPage> createState() => _PermissionsPageState();
}

class _PermissionsPageState extends State<PermissionsPage> {
  bool _smsEnabled = false;
  bool _notificationsEnabled = true;

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      appBar: AppBar(
        title: const Text('Permissions'),
        backgroundColor: Colors.transparent,
        elevation: 0,
        leading: BackButton(onPressed: () => context.pop()),
      ),
      body: Padding(
        padding: const EdgeInsets.all(PayProofTokens.space6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Optional Permissions',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              'Each permission is explained before you grant it. You can change these later.',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: tokens.text2,
                  ),
            ),
            const SizedBox(height: 32),
            _PermissionTile(
              icon: Icons.sms,
              title: 'Read SMS',
              subtitle: 'Auto-detect bank credit/debit messages for verification',
              explanation: 'Only used to parse bank SMS for payment credits. No SMS is stored or sent.',
              enabled: _smsEnabled,
              onChanged: (v) => setState(() => _smsEnabled = v),
            ),
            const SizedBox(height: 16),
            _PermissionTile(
              icon: Icons.notifications,
              title: 'Notifications',
              subtitle: 'Receive risk alerts and payment confirmations',
              explanation: 'Push and in-app notifications for payment events and warnings.',
              enabled: _notificationsEnabled,
              onChanged: (v) => setState(() => _notificationsEnabled = v),
            ),
            const SizedBox(height: 32),
            const Text(
              'No Accessibility Service, no overlays, no silent clipboard reads.',
              style: TextStyle(fontSize: 12, color: tokens.text2),
            ),
            const SizedBox(height: 24),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () => context.go('/home'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: tokens.primary,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: const Text('Finish Setup'),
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

class _PermissionTile extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final String explanation;
  final bool enabled;
  final ValueChanged<bool> onChanged;

  const _PermissionTile({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.explanation,
    required this.enabled,
    required this.onChanged,
  });

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;

    return Container(
      decoration: BoxDecoration(
        color: tokens.card,
        borderRadius: BorderRadius.circular(tokens.radiusMd),
        border: Border.all(color: tokens.border),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          ListTile(
            leading: Icon(icon, color: tokens.primary),
            title: Text(title, style: const TextStyle(fontWeight: FontWeight.w500)),
            subtitle: Text(subtitle, style: TextStyle(fontSize: 12, color: tokens.text2)),
            trailing: Switch(value: enabled, onChanged: onChanged),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
            child: Text(
              explanation,
              style: TextStyle(fontSize: 11, color: tokens.text2),
            ),
          ),
        ],
      ),
    );
  }
}
