import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:payproof/app/core/theme/payproof_theme.dart';
import 'package:payproof/app/core/theme/theme_provider.dart';
import 'package:payproof/app/core/providers/app_providers.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

/// Settings page — theme, biometric, sandbox toggle, notification settings
class SettingsPage extends ConsumerWidget {
  const SettingsPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final themeMode = ref.watch(themeModeProvider);
    final authState = ref.watch(authStateProvider);
    final tokens = PayProofTokens;

    return Scaffold(
      backgroundColor: tokens.bg,
      appBar: AppBar(
        title: const Text('Settings'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: ListView(
        children: [
          // Account section
          SectionTile('Account', context),
          ListTile(
            title: const Text('Profile'),
            subtitle: Text(authState.phone ?? 'Not set'),
            trailing: const Icon(Icons.chevron_right),
            onTap: () {},
          ),
          ListTile(
            title: const Text('Biometric Lock'),
            trailing: Switch(
              value: authState.biometricEnabled,
              onChanged: (v) {},
            ),
          ),
          ListTile(
            title: const Text('Change PIN'),
            trailing: const Icon(Icons.chevron_right),
            onTap: () {},
          ),
          const Divider(),

          // Sandbox section
          SectionTile('Sandbox', context),
          ListTile(
            title: const Text('Sandbox Mode'),
            subtitle: const Text('Virtual money only - no real transactions'),
            trailing: Switch(
              value: true,
              onChanged: (v) {},
            ),
          ),
          ListTile(
            title: const Text('Reset Demo Data'),
            subtitle: const Text('Clear all sandbox transactions'),
            trailing: const Icon(Icons.delete_outline, color: tokens.danger),
            onTap: () {},
            textColor: tokens.danger,
          ),
          const Divider(),

          // Notifications section
          SectionTile('Notifications', context),
          ListTile(
            title: const Text('Credit Messages'),
            subtitle: const Text('Receive credit/debit notifications'),
            trailing: Switch(value: true, onChanged: (v) {}),
          ),
          ListTile(
            title: const Text('Warnings'),
            subtitle: const Text('Risk alerts for suspicious payments'),
            trailing: Switch(value: true, onChanged: (v) {}),
          ),
          ListTile(
            title: const Text('Voice Confirmation'),
            subtitle: const Text('Spoken confirmation in Hindi/English'),
            trailing: Switch(value: false, onChanged: (v) {}),
          ),
          const Divider(),

          // Theme section
          SectionTile('Appearance', context),
          ListTile(
            title: const Text('Theme'),
            trailing: DropdownButton<ThemeMode>(
              value: themeMode,
              onChanged: (v) => ref.read(themeModeProvider.notifier).setThemeMode(v!),
              items: const [
                DropdownMenuItem(value: ThemeMode.light, child: Text('Light')),
                DropdownMenuItem(value: ThemeMode.dark, child: Text('Dark')),
                DropdownMenuItem(value: ThemeMode.system, child: Text('System')),
              ],
            ),
          ),
          const Divider(),

          // Legal section
          SectionTile('Legal', context),
          ListTile(
            title: const Text('Privacy Policy'),
            trailing: const Icon(Icons.chevron_right),
            onTap: () {},
          ),
          ListTile(
            title: const Text('Terms of Service'),
            trailing: const Icon(Icons.chevron_right),
            onTap: () {},
          ),
          ListTile(
            title: const Text('Delete Account'),
            subtitle: const Text('Permanently delete your account and data'),
            trailing: const Icon(Icons.delete_outline, color: tokens.danger),
            onTap: () {},
            textColor: tokens.danger,
          ),
          const SizedBox(height: 24),
          const Center(
            child: Text(
              'PayProof is not a payment app and is not affiliated with NPCI or any bank.',
              textAlign: TextAlign.center,
              style: TextStyle(color: Color(0xFF94A3B8), fontSize: 12),
            ),
          ),
          const SizedBox(height: 16),
        ],
      ),
    );
  }
}

class SectionTile extends StatelessWidget {
  final String title;
  final BuildContext context;

  const SectionTile(this.title, this.context, {super.key});

  @override
  Widget build(BuildContext context) {
    final tokens = PayProofTokens;
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
      child: Text(
        title,
        style: const TextStyle(
          fontSize: 12,
          fontWeight: FontWeight.w600,
          color: Color(0xFF64748B),
          letterSpacing: 0.5,
        ),
      ),
    );
  }
}
