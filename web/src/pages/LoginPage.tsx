import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { api } from '../api/client';

type Step = 'phone' | 'otp' | 'register';

export const LoginPage = () => {
  const { t } = useTranslation();
  const { isLoading } = useAuth();

  const [step, setStep] = useState<Step>('phone');
  const [phone, setPhone] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [otp, setOtp] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const maskedPhone = phone.length >= 10
    ? `+91 XXXX XX ${phone.slice(-4)}`
    : '';

  const isValidPhone = /^\+?91\d{10}$/.test(phone.replace(/\D/g, ''));

  const handleRequestOTP = () => {
    const digits = phone.replace(/\D/g, '');
    const normalized = digits.length === 10 ? `+91${digits}` : phone;

    setLoading(true);
    setError('');
    try {
      const response = await api.post('/auth/otp/request', { phone: normalized });
      if (response.data.status === 'otp_sent') {
        setStep('otp');
      } else {
        setError('Failed to send OTP. Please try again.');
      }
    } catch (err: any) {
      setError('Failed to send OTP. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOTP = () => {
    const digits = phone.replace(/\D/g, '');
    const normalized = digits.length === 10 ? `+91${digits}` : phone;

    setLoading(true);
    setError('');
    try {
      const response = await api.post('/auth/otp/verify', { phone: normalized, otp });
      if (response.data.status === 'verified') {
        await useAuth().login(normalized, otp);
      } else {
        setError('Invalid OTP. Please try again.');
      }
    } catch (err: any) {
      setError('Invalid OTP. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = () => {
    const digits = phone.replace(/\D/g, '');
    const normalized = digits.length === 10 ? `+91${digits}` : phone;
    const upiId = `${normalized.replace('+91', '')}@payproof-demo`;

    setLoading(true);
    setError('');
    try {
      const response = await api.post('/sandbox/register', {
        display_name: displayName || 'User',
        upi_id: upiId,
      });
      if (response.data.status === 'registered') {
        const response = await api.post('/auth/otp/verify', { phone: normalized, otp: '' });
        setStep('otp');
      } else {
        setError('Registration failed. Please try again.');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const back = () => {
    setStep('phone');
    setOtp('');
    setError('');
  };

  return (
    <div style={{ backgroundColor: '#F1F5F9' }} className="min-h-screen flex items-center justify-center p-4 md:p-8">
      <div style={{ backgroundColor: '#FFFFFF', borderRadius: '14px' }} className="w-full max-w-md p-6 md:p-8 shadow-sm border border-[#E2E8F0]">
        <h1 style={{ color: '#101828' }} className="text-2xl font-bold mb-4">
          {t('sign_in')}
        </h1>

        {step === 'phone' && (
          <form onSubmit={handleRequestOTP}>
            <div style={{ mb: 6 }} className="text-sm mb-2">
              {t('phone_number')}
            </div>
            <div className="relative mb-6">
              <span style={{ color: '#64748B', position: 'absolute', left: 4, top: 4 }}>+91</span>
              <input
                type="tel"
                value={phone}
                onChange={(e) => setPhone(e.target.value.replace(/\D/g, '').slice(0, 10))}
                placeholder="XXXXXXXXXX"
                maxLength={10}
                disabled={loading}
                className="w-full pl-12 pr-4 py-4 bg-white border border-[#E2E8F0] rounded-[14px] text-[#101828] focus:outline-none focus:ring-2 focus:ring-[#2563EB] focus:border-transparent transition-all disabled:opacity-70"
              />
            </div>
            <button
              type="submit"
              disabled={loading || !isValidPhone}
              className={`w-full py-4 rounded-[14px] font-semibold text-white transition-all disabled:opacity-50 disabled:cursor-not-allowed bg-[#2563EB] hover:bg-[#1D4ED8]`}
            >
              {loading ? t('sending_otp') : t('send_otp')}
            </button>
          </form>

          {step === 'phone' && (
            <p style={{ color: '#64748B', mb: 4 }} className="text-sm mb-2">
              {t('otp_will_be_sent', { phone: maskedPhone })}
              <span style={{ color: '#2563EB', fontWeight: 600, cursor: 'pointer' }} onClick={() => setStep('register')}>{t('new_user')}</span>
            </p>
          )}

          {step === 'otp' && (
            <>
              <div style={{ backgroundColor: '#DCFCE7', color: '#16A34A' }} className="inline-flex items-center justify-center w-12 h-12 rounded-full mb-4 mx-auto">
                <CheckCircle size={24} />
              </div>
              <h1 style={{ color: '#101828' }} className="text-2xl font-bold">{t('verify_otp')}</h1>
              <p style={{ color: '#64748B', mb: 4 }} className="text-sm mb-2">
                {t('otp_sent_to', { phone: maskedPhone })}
              </p>
              <form onSubmit={() => { handleVerifyOTP(); }}>
                {[1, 2, 3, 4, 5, 6].map((i) => (
                  <input
                    key={i}
                    type="text"
                    maxLength={1}
                    value={otp[i - 1] || ''}
                    onChange={(e) => {
                      const val = e.target.value.replace(/\D/g, '').slice(0, 1);
                      setOtp(prev => prev.slice(0, i - 1) + val + prev.slice(i));
                    }}
                    disabled={loading}
                    className="w-8 h-10 bg-white border border-[#E2E8F0] rounded-[14px] text-[#101828] text-center text-lg font-medium focus:outline-none focus:ring-2 focus:ring-[#2563EB] focus:border-transparent transition-all disabled:opacity-70"
                  />
                })}
              </div>
              <button
                type="submit"
                disabled={loading || otp.length !== 6}
                className={`w-full py-4 rounded-[14px] font-semibold text-white transition-all disabled:opacity-50 disabled:cursor-not-allowed bg-[#2563EB] hover:bg-[#1D4ED8]`}
              >
                {loading ? t('verifying') : t('verify')}
              </button>
            </form>

            {step === 'otp' && (
              <>
                <p style={{ color: '#64748B', mb: 4 }} className="mb-4">
                  {t('change_phone')}
                </button>
              </>
            )}

            {step === 'register' && (
              <>
                <div style={{ backgroundColor: '#DBEAFE', color: '#2563EB' }} className="inline-flex items-center justify-center w-12 h-12 rounded-full mb-4 mx-auto">
                  <Shield size={24} />
                </div>
                <h1 style={{ color: '#101828' }} className="text-2xl font-bold">
                  {t('create_account')}
                </h1>
                <p style={{ color: '#64748B', mb: 4 }} className="text-sm mb-2">
                  {t('join_payproof')}
                </p>
                <form onSubmit={handleRegister}>
                  <label className="block text-sm font-medium text-[#64748B]" mb:2>{{t('full_name')}}</label>
                  <input
                    type="text"
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                    placeholder="e.g. Asha Sharma"
                    disabled={loading}
                    className="w-full py-4 bg-white border border-[#E2E8F0] rounded-[14px] text-[#101828] focus:outline-none focus:ring-2 focus:ring-[#2563EB] focus:border-transparent transition-all disabled:opacity-70"
                  />
                  <label className="block text-sm font-medium text-[#64748B]" mb:2 style={{ color: '#64748B' }}>
                    {t('phone_number')}
                  </label>
                  <div className="relative mb-6">
                    <span className="absolute left-4 top-4 text-[#64748B]" style={{ color: '#64748B' }}>+91</span>
                    <input
                      type="tel"
                      value={phone}
                      onChange={(e) => setPhone(e.target.value.replace(/\D/g, '').slice(0, 10))}
                      placeholder="XXXXXXXXXX"
                      maxLength={10}
                      disabled={loading}
                      className="w-full pl-12 pr-4 py-4 bg-white border border-[#E2E8F0] rounded-[14px] text-[#101828] focus:outline-none focus:ring-2 focus:ring-[#2563EB] focus:border-transparent transition-all disabled:opacity-70"
                    />
                  </div>
                  <button
                    type="submit"
                    disabled={loading || !displayName.trim() || !isValidPhone}
                    className={`w-full py-4 rounded-[14px] font-semibold text-white transition-all disabled:opacity-50 disabled:cursor-not-allowed bg-[#2563EB] hover:bg-[#1D4ED8]`}
                  >
                    {loading ? t('creating_account') : t('create_account_btn')}
                  </button>
                </form>

                {step === 'register' && (
                  <>
                    <div style={{ backgroundColor: '#DBEAFE', color: '#2563EB' }} className="inline-flex items-center justify-center w-12 h-12 rounded-full mb-4 mx-auto">
                      <Shield size={24} />
                    </div>
                    <h1 style={{ color: '#101828' }} className="text-2xl font-bold">
                      {t('create_account')}
                    </h1>
                    <p style={{ color: '#64748B', mb: 4 }} className="text-sm mb-2">
                      {t('join_payproof')}
                    </p>
                    <form onSubmit={handleRegister}>
                      <label className="block text-sm font-medium text-[#64748B]" mb:2>{{t('full_name')}}</label>
                      <input
                        type="text"
                        value={displayName}
                        onChange={(e) => setDisplayName(e.target.value)}
                        placeholder="e.g. Asha Sharma"
                        disabled={loading}
                        className="w-full py-4 bg-white border border-[#E2E8F0] rounded-[14px] text-[#101828] focus:outline-none focus:ring-2 focus:ring-[#2563EB] focus:border-transparent transition-all disabled:opacity-70"
                      />
                      <label className="block text-sm font-medium text-[#64748B]" mb:2 style={{ color: '#64748B' }}>
                        {t('phone_number')}
                      </label>
                      <div className="relative mb-6">
                        <span className="absolute left-4 top-4 text-[#64748B]" style={{ color: '#64748B' }}>+91</span>
                        <input
                          type="tel"
                          value={phone}
                          onChange={(e) => setPhone(e.target.value.replace(/\D/g, '').slice(0, 10))}
                          placeholder="XXXXXXXXXX"
                          maxLength={10}
                          disabled={loading}
                          className="w-full pl-12 pr-4 py-4 bg-white border border-[#E2E8F0] rounded-[14px] text-[#101828] focus:outline-none focus:ring-2 focus:ring-[#2563EB] focus:border-transparent transition-all disabled:opacity-70"
                        />
                      </div>
                      <button
                        type="submit"
                        disabled={loading || !displayName.trim() || !isValidPhone}
                        className={`w-full py-4 rounded-[14px] font-semibold text-white transition-all disabled:opacity-50 disabled:cursor-not-allowed bg-[#2563EB] hover:bg-[#1D4ED8]`}
                      >
                        {loading ? t('creating_account') : t('create_account_btn')}
                      </button>
                    </form>

                    {step === 'register' && (
                      <>
                        <p style={{ color: '#64748B', mb: 4 }} className="text-sm mb-2">
                          {t('already_have_account')}
                        </button>{t('sign_in')}
                      </>
                    </>
                  )}
                </>
              </>
            )}
          </>
        )}
      </div>
    </div>
  );

type Step = 'phone' | 'otp' | 'register';
interface DashboardSummary {
  total_checks: number;
  green_count: number;
  yellow_count: number;
  red_count: number;
  recent_checks: any[];
  flagged_over_time: { date: string; count: number }[];
}
const COLORS = {
  GREEN: '#22c55e',
  YELLOW: '#eab308',
  RED: '#ef4444',
};