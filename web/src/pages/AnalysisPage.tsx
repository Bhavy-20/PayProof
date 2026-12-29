
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { api } from '../api/client';

export const AnalysisPage = () => {
  const { t } = useTranslation();

  const [input, setInput] = useState('');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const analyze = async () => {
    if (!input.trim()) return;

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await api.analysisApi.analyzeMessage(input);
      setResult(response.data);
    } catch (err) {
      console.error(err);
      setError('Failed to analyze message. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 p-6">
      <div className="max-w-3xl mx-auto">

        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow mb-6">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100">
            {t('check_link_message')}
          </h2>

          <p className="text-gray-600 dark:text-gray-300 mb-4">
            {t('paste_url_message_desc')}
          </p>

          <input
            type="text"
            placeholder={t('paste_url_placeholder')}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
            className="w-full mb-4 p-3 border rounded-lg dark:bg-gray-700 dark:text-white"
          />

          <button
            onClick={analyze}
            disabled={loading || !input.trim()}
            className="px-5 py-2 rounded-lg bg-blue-600 text-white disabled:opacity-50"
          >
            {loading ? 'Analyzing...' : t('analyze')}
          </button>
        </div>

        {error && (
          <div className="bg-red-100 text-red-700 p-4 rounded-lg mb-4">
            {error}
          </div>
        )}

        {result && (
          <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow mt-6">
            <h3 className="text-lg font-medium text-gray-900 dark:text-gray-100 mb-4">
              {t('analysis_results')}
            </h3>

            {result.risk_level === 'RED' && (
              <div className="bg-red-100 text-red-700 p-3 rounded mb-4">
                {t('high_risk')}
              </div>
            )}

            {result.risk_level === 'YELLOW' && (
              <div className="bg-yellow-100 text-yellow-800 p-3 rounded mb-4">
                {t('medium_risk')} — {t('verify_before_proceeding')}
              </div>
            )}

            <div className="grid grid-cols-2 gap-4 mb-4">
              <div>
                <p className="text-sm text-gray-500">
                  {t('risk_level')}
                </p>
                <p className={`text-2xl font-bold ${
                  result.risk_level === 'GREEN'
                    ? 'text-green-600'
                    : result.risk_level === 'YELLOW'
                    ? 'text-yellow-600'
                    : 'text-red-600'
                }`}>
                  {t(String(result.risk_level || '').toLowerCase())}
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-500">
                  {t('confidence')}
                </p>
                <p className="text-2xl font-bold">
                  {Math.round((result.risk_score || 0) * 100)}%
                </p>
              </div>
            </div>

            <div className="space-y-3">
              {(result.reasons || []).map((reason: string, index: number) => (
                <div
                  key={index}
                  className="px-3 py-2 rounded bg-gray-100 dark:bg-gray-700 text-sm"
                >
                  {t(reason)}
                </div>
              ))}
            </div>

            {result.details?.urls_found?.length > 0 && (
              <div className="mt-4">
                <p className="text-sm text-gray-500">
                  {t('urls_found')}
                </p>
                <p className="mt-1 break-all text-blue-600 underline">
                  {result.details.urls_found[0]}
                </p>
              </div>
            )}

            <button
              onClick={() => api.analysisApi.exportCSV({ search: input })}
              className="mt-4 px-5 py-2 rounded-lg bg-blue-600 text-white"
            >
              {t('export_results')}
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
