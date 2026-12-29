
import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { api } from '../api/client';

interface RiskAssessment {
  module: string;
  risk_score: number;
  level: 'GREEN' | 'YELLOW' | 'RED';
  reasons: string[];
  evidence: Record<string, any>;
  recommended_action: string;
}

export const ResultsPage = () => {
const { user } = useAuth();
  const { t } = useTranslation();

  const [risk, setRisk] = useState<RiskAssessment | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.dashboard.checks({ page: 1, limit: 1, module: 'all' })
        .then((resp: any) => {
        const checks = resp?.data?.data || [];
        if (checks.length > 0) {
          setRisk(checks[0]);
        }
      })
      .catch(() => {
        setError('Unable to load results.');
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const getColor = (level: string) => {
    if (level === 'GREEN') return 'text-green-600';
    if (level === 'YELLOW') return 'text-yellow-500';
    return 'text-red-600';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <p>Loading results...</p>
      </div>
    );
  }

  if (error) {
    return <div className="p-6 text-center text-red-500">{error}</div>;
  }

  if (!user || !risk) {
    return <div className="p-6 text-center">{t('loading_results')}</div>;
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 p-6">
      <div className="max-w-2xl mx-auto">
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-4">
            {t('results_for_check')}
          </h2>

          <div className="text-center py-8">
            <p className="text-sm text-gray-500 dark:text-gray-300">
              {t('risk_score')}
            </p>
            <p className={`text-5xl font-bold ${getColor(risk.level)}`}>
              {Math.round(risk.risk_score * 100)}%
            </p>
            <p className={`mt-2 font-semibold ${getColor(risk.level)}`}>
              {t(risk.level.toLowerCase())}
            </p>
          </div>

          <div className="grid grid-cols-2 gap-4 mb-6">
            <div>
              <p className="text-sm text-gray-500 dark:text-gray-300">
                {t('risk_level')}
              </p>
              <p className={`text-xl font-bold ${getColor(risk.level)}`}>
                {t(risk.level.toLowerCase())}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500 dark:text-gray-300">
                {t('risk_score')}
              </p>
              <p className="text-xl font-bold">
                {Math.round(risk.risk_score * 100)}%
              </p>
            </div>
          </div>

          <div className="mb-6">
            <h3 className="font-medium text-gray-900 dark:text-gray-100 mb-3">
              {t('module_breakdown')}
            </h3>

            {risk.evidence?.module_breakdown &&
              Object.entries(risk.evidence.module_breakdown).map(([module, count]) => (
                <div
                  key={module}
                  className="p-3 rounded border border-gray-200 dark:border-gray-600 mb-2"
                >
                  <p className="text-xs text-gray-500 dark:text-gray-400 capitalize">
                    {module}
                  </p>
                  <p className="text-sm font-medium">{String(count)}</p>
                </div>
              ))}
          </div>

          <div>
            <p className="text-sm text-gray-500 dark:text-gray-300 mb-2">
              {t('reasons')}
            </p>
            <ul className="list-disc list-inside space-y-1 text-sm">
              {risk.reasons?.map((reason, index) => (
                <li key={index} className="text-gray-700 dark:text-gray-300">
                  {t(reason)}
                </li>
              ))}
            </ul>
          </div>

          <div className="p-4 rounded bg-gray-100 dark:bg-gray-700 mt-4">
            <p className="font-medium">{t('recommended_action')}</p>
            <p>{t(risk.recommended_action)}</p>
          </div>
        </div>
      </div>
    </div>
  );
};
