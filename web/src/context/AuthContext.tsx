import { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import { api } from '../api/client';
import type { User } from '../api/client';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (phone: string, otp: string) => Promise<void>;
  register: (phone: string, display_name: string) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const checkAuth = async () => {
    try {
      // Try to get user from sandbox endpoint
      // In real app, this would use JWT/cookie auth
      const response = await api.get('/sandbox/balance', {
        params: { upi_id: 'asha@payproof-demo' }, // Demo user
      });

      // Validate response structure
      if (response.data && typeof response.data === 'object' && response.data.upi_id) {
        setUser({
          id: 1,
          phone: response.data.upi_id,
          display_name: 'Demo User',
          upi_id: response.data.upi_id,
          balance: Number(String(response.data.balance ?? 0).replace(/,/g, '')),
          sandbox_enabled: true,
        });
      } else {
        // Response unexpected - treat as not authenticated
        setUser(null);
      }
    } catch (error) {
      // Not authenticated
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    checkAuth();
  }, []);

  const login = async (phone: string, otp: string) => {
    const response = await api.post('/auth/otp/verify', { phone, otp });
    if (response.data.status === 'verified') {
      await checkAuth();
    }
  };

  const register = async (phone: string, display_name: string) => {
    const response = await api.post('/sandbox/register', { display_name, upi_id: phone });
    if (response.data.status === 'registered') {
      await checkAuth();
    }
  };

  const logout = () => {
    setUser(null);
  };

  const refreshUser = async () => {
    await checkAuth();
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        login,
        register,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
}