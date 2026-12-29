import 'package:flutter_riverpod/flutter_riverpod.dart';

/// Auth state provider
final authStateProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  return AuthNotifier();
});

class AuthState {
  final bool isAuthenticated;
  final bool isOnboardingComplete;
  final String? phone;
  final String? upiId;
  final bool biometricEnabled;

  const AuthState({
    this.isAuthenticated = false,
    this.isOnboardingComplete = false,
    this.phone,
    this.upiId,
    this.biometricEnabled = false,
  });

  AuthState copyWith({
    bool? isAuthenticated,
    bool? isOnboardingComplete,
    String? phone,
    String? upiId,
    bool? biometricEnabled,
  }) {
    return AuthState(
      isAuthenticated: isAuthenticated ?? this.isAuthenticated,
      isOnboardingComplete: isOnboardingComplete ?? this.isOnboardingComplete,
      phone: phone ?? this.phone,
      upiId: upiId ?? this.upiId,
      biometricEnabled: biometricEnabled ?? this.biometricEnabled,
    );
  }
}

class AuthNotifier extends StateNotifier<AuthState> {
  AuthNotifier() : super(const AuthState());

  void setAuthenticated(String phone, String upiId, {bool biometric = false}) {
    state = state.copyWith(
      isAuthenticated: true,
      isOnboardingComplete: true,
      phone: phone,
      upiId: upiId,
      biometricEnabled: biometric,
    );
  }

  void logout() {
    state = const AuthState();
  }
}

/// Sandbox balance provider
final sandboxBalanceProvider = StateNotifierProvider<SandboxBalanceNotifier, double>((ref) {
  return SandboxBalanceNotifier();
});

class SandboxBalanceNotifier extends StateNotifier<double> {
  SandboxBalanceNotifier() : super(10000.00);

  void setBalance(double balance) => state = balance;
  void credit(double amount) => state += amount;
  void debit(double amount) => state -= amount;
}

/// Risk verdict provider
final riskVerdictProvider = StateNotifierProvider<RiskVerdictNotifier, RiskVerdict>((ref) {
  return RiskVerdictNotifier();
});

class RiskVerdict {
  final String level; // GREEN, YELLOW, RED
  final String title;
  final String subtitle;
  final Color color;
  final IconData icon;

  const RiskVerdict({
    required this.level,
    required this.title,
    required this.subtitle,
    required this.color,
    required this.icon,
  });
}

class RiskVerdictNotifier extends StateNotifier<RiskVerdict> {
  RiskVerdictNotifier() : super(const RiskVerdict(
    level: 'GREEN',
    title: 'Safe',
    subtitle: 'This payment looks safe',
    color: Color(0xFF16A34A),
    icon: Icons.check_circle,
  ));

  void setVerdict(String level, String title, String subtitle, Color color, IconData icon) {
    state = RiskVerdict(
      level: level,
      title: title,
      subtitle: subtitle,
      color: color,
      icon: icon,
    );
  }

  void reset() {
    state = const RiskVerdict(
      level: 'GREEN',
      title: 'Safe',
      subtitle: 'This payment looks safe',
      color: Color(0xFF16A34A),
      icon: Icons.check_circle,
    );
  }
}
