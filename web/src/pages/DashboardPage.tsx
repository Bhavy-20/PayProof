import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { api } from '../api/client';
import { navigate } from 'react-router-dom';
import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { Shield, CheckCircle, AlertTriangle, XCircle } from 'lucide-react';

interface DashboardCheck {
  reference: string;
  amount: number;
  status: string;
  verdict: 'GREEN' | 'YELLOW' | 'RED';
  created_at: string;
  direction: string;
  sender_upi: string;
  receiver_upi: string;
}

interface DashboardSummary {
  total_checks: number;
  green_count: number;
  yellow_count: number;
  red_count: number;
  recent_checks: DashboardCheck[];
  flagged_over_time: { date: string; count: number }[];
}

const COLORS = {
  GREEN: '#22c55e',
  YELLOW: '#eab308',
  RED: '#ef4444',
};

export const DashboardPage = () => {
  const { user, isLoading } = useAuth();

  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(false);

  const loadDashboard = async () => {
    setLoading(true);
    try {
      const [summaryResp, checksResp] = await Promise.all([
        api.dashboard.summary(),
        api.dashboard.checks({ page: 1, limit: 10 }),
      ]);

      const summaryData = summaryResp?.data || {};
      const checksData: DashboardCheck[] = Array.isArray(checksResp?.data?.items)
        ? checksResp.data.items
        : [];

      setSummary({
        total_checks: summaryData.total_checks ?? 0,
        green_count: summaryData.green_count ?? 0,
        yellow_count: summaryData.yellow_count ?? 0,
        red_count: summaryData.red_count ?? 0,
        recent_checks: checksData,
        flagged_over_time: summaryData.flagged_over_time ?? [],
      });
    } catch (error) {
      console.error('Failed to load dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  if (isLoading || loading) {
    return (
      <div
        style={{ backgroundColor: '#F1F5F9' }}
        className="flex items-center justify-center min-h-screen"
      >
        <p className="text-gray-500">Loading dashboard...</p>
      </div>
    );
  }

  if (!user) {
    return (
      <div
        style={{ backgroundColor: '#F1F5F9' }}
        className="flex items-center justify-center min-h-screen"
      >
        <p className="text-gray-500">Please log in</p>
      </div>
    );
  }

  // Risk distribution data for pie chart
  const riskDistributionData = [
    { name: 'Green', value: summary?.green_count ?? 0, color: COLORS.GREEN },
    { name: 'Yellow', value: summary?.yellow_count ?? 0, color: COLORS.YELLOW },
    { name: 'Red', value: summary?.red_count ?? 0, color: COLORS.RED },
  ].filter((d) => d.value > 0);

  const flaggedOverTimeData = summary?.flagged_over_time ?? [];

  return (
    <div
      style={{ backgroundColor: '#F1F5F9', fontFamily: 'Inter, sans-serif' }}
      className="min-h-screen p-4 md:p-6 lg:p-8"
    >
      {/* Header */}
      <div className="mb-6">
        <h1
          style={{ color: '#101828' }}
          className="text-2xl md:text-3xl font-bold mb-1"
        >
          PayProof Dashboard
        </h1>
        <p style={{ color: '#64748b' }} className="text-sm md:text-base">
          Welcome back, {user?.display_name || 'User'} — here's your security overview
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <KpiCard
          title="Total Checks"
          value={summary?.total_checks ?? 0}
          color="#2563EB"
          icon={<Shield size={24} />}
          bgColor="#dbeafe"
        />
        <KpiCard
          title="Green"
          value={summary?.green_count ?? 0}
          color="#22c55e"
          icon={<CheckCircle size={24} />}
          bgColor="#dcfce7"
        />
        <KpiCard
          title="Yellow"
          value={summary?.yellow_count ?? 0}
          color="#eab308"
          icon={<AlertTriangle size={24} />}
          bgColor="#fef9c3"
        />
        <KpiCard
          title="Red"
          value={summary?.red_count ?? 0}
          color="#ef4444"
          icon={<XCircle size={24} />}
          bgColor="#fee2e2"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-6">
        {/* Risk Distribution Pie Chart */}
        <div
          style={{ backgroundColor: '#FFFFFF', borderRadius: '14px' }}
          className="p-4 md:p-6 shadow-sm"
        >
          <h2
            style={{ color: '#101828' }}
            className="text-lg font-semibold mb-4"
          >
            Risk Distribution
          </h2>
          {riskDistributionData.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={riskDistributionData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {riskDistributionData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-400">
              No data available
            </div>
          )}
        </div>

        {/* Flagged Over Time Bar Chart */}
        <div
          style={{ backgroundColor: '#FFFFFF', borderRadius: '14px' }}
          className="p-4 md:p-6 shadow-sm"
        >
          <h2
            style={{ color: '#101828' }}
            className="text-lg font-semibold mb-4"
          >
            Flagged Over Time
          </h2>
          {flaggedOverTimeData.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={flaggedOverTimeData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis
                  dataKey="date"
                  tick={{ fontSize: 12, fill: '#64748b' }}
                  tickFormatter={(val: string) => val.slice(5)}
                />
                <YAxis tick={{ fontSize: 12, fill: '#64748b' }} allowDecimals={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#FFFFFF',
                    border: '1px solid #e2e8f0',
                    borderRadius: '8px',
                  }}
                />
                <Bar dataKey="count" fill="#2563EB" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-400">
              No data available
            </div>
          )}
        </div>
      </div>

      {/* Recent Activity Table */}
      <div
        style={{ backgroundColor: '#FFFFFF', borderRadius: '14px' }}
        className="p-4 md:p-6 shadow-sm"
      >
        <h2
          style={{ color: '#101828' }}
          className="text-lg font-semibold mb-4"
        >
          Recent Activity
        </h2>

        {summary?.recent_checks && summary.recent_checks.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead>
                <tr style={{ borderBottom: '2px solid #e2e8f0' }}>
                  <th className="p-3 font-medium text-gray-500">Reference</th>
                  <th className="p-3 font-medium text-gray-500">Risk Level</th>
                  <th className="p-3 font-medium text-gray-500">Amount</th>
                  <th className="p-3 font-medium text-gray-500">Sender</th>
                  <th className="p-3 font-medium text-gray-500">Receiver</th>
                  <th className="p-3 font-medium text-gray-500">Time</th>
                </tr>
              </thead>
              <tbody>
                {summary.recent_checks.map((check) => (
                  <tr
                    key={check.reference}
                    className="border-b border-gray-100 hover:bg-gray-50 transition-colors"
                  >
                    <td className="p-3 font-mono text-xs text-gray-700">
                      {check.reference}
                    </td>
                    <td className="p-3">
                      <span
                        className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
                        style={{
                          backgroundColor:
                            check.verdict === 'GREEN'
                              ? '#dcfce7'
                              : check.verdict === 'YELLOW'
                              ? '#fef9c3'
                              : '#fee2e2',
                          color:
                            check.verdict === 'GREEN'
                              ? '#16a34a'
                              : check.verdict === 'YELLOW'
                              ? '#ca8a04'
                              : '#dc2626',
                        }}
                      >
                        {check.verdict}
                      </span>
                    </td>
                    <td className="p-3 font-medium text-gray-900">
                      ₹{check.amount.toLocaleString('en-IN')}
                    </td>
                    <td className="p-3 text-gray-600 text-xs">
                      {check.sender_upi || '—'}
                    </td>
                    <td className="p-3 text-gray-600 text-xs">
                      {check.receiver_upi || '—'}
                    </td>
                    <td className="p-3 text-gray-500 text-xs">
                      {new Date(check.created_at).toLocaleString('en-IN', {
                        day: '2-digit',
                        month: 'short',
                        hour: '2-digit',
                        minute: '2-digit',
                      })}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-8 text-gray-400">
            No recent activity found.
          </div>
        )}
      </div>
    </div>
  );
};

// KPI Card Component
function KpiCard({
  title,
  value,
  color,
  icon,
  bgColor,
}: {
  title: string;
  value: number;
  color: string;
  icon: React.ReactNode;
  bgColor: string;
}) {
  return (
    <div
      style={{ backgroundColor: '#FFFFFF', borderRadius: '14px' }}
      className="p-4 md:p-5 shadow-sm flex items-center gap-4"
    >
      <div
        style={{ backgroundColor: bgColor, color: color, borderRadius: '12px' }}
        className="p-3 flex items-center justify-center"
      >
        {icon}
      </div>
      <div>
        <p className="text-sm text-gray-500 mb-0.5">{title}</p>
        <p className="text-2xl font-bold" style={{ color: '#101828' }}>
          {value.toLocaleString('en-IN')}
        </p>
      </div>
    </div>
  );
}
