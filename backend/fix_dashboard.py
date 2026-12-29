import re

with open('/e/PayProof/web/src/pages/DashboardPage.tsx', 'r') as f:
    content = f.read()

# 1. Update interface
old_interface = """interface DashboardSummary {
  total_checks?: number;
  green_count?: number;
  yellow_count?: number;
  red_count?: number;
  recent_checks: {
    level: 'GREEN' | 'YELLOW' | 'RED';
    timestamp: string;
    evidence?: { amount: number };
    recommended_action: string;
    module: string;
  }[];
  flagged_over_time: { date: string; count: number }[];
}"""

new_interface = """interface DashboardCheck {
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
}"""

assert old_interface in content, 'Interface not found'
content = content.replace(old_interface, new_interface)

# 2. Update loadDashboard
old_load = """      const summaryData = summaryResp?.data || null;
      const checksData = checksResp?.data?.data || checksResp?.data || [];

      setSummary({
        ...summaryData,
        recent_checks: checksData,
      });"""

new_load = """      const summaryData = summaryResp?.data || null;
      const checksData = checksResp?.data?.items || [];

      setSummary({
        total_checks: summaryData?.total_checks ?? 0,
        green_count: summaryData?.green_count ?? 0,
        yellow_count: summaryData?.yellow_count ?? 0,
        red_count: summaryData?.red_count ?? 0,
        recent_checks: checksData,
        flagged_over_time: summaryData?.flagged_over_time ?? [],
      });"""

assert old_load in content, 'Load code not found'
content = content.replace(old_load, new_load)

# 3. Update filter
old_filter = """                const count = summary?.recent_checks?.filter(
                  (check) => check.level === level
                ).length || 0;"""
new_filter = """                const count = summary?.recent_checks?.filter(
                  (check) => check.verdict === level
                ).length || 0;"""
assert old_filter in content, 'Filter not found'
content = content.replace(old_filter, new_filter)

# 4. Update render (use string concatenation to avoid f-string issues)
old_render = """                {summary?.recent_checks?.map((check) => (
                  <tr key={check.timestamp} className="border-b dark:border-gray-700">
                    <td className="p-3">{check.module}</td>
                    <td className={`p-3 font-medium text-${check.level.toLowerCase()}-600`}>
                      {t(check.level.toLowerCase())}
                    </td>
                    <td className="p-3">{check.evidence?.amount ? 'Rs. ' + check.evidence.amount : 'N/A'}</td>
                    <td className="p-3">{check.recommended_action}</td>
                    <td className="p-3">{check.timestamp}</td>
                  </tr>
                ))}"""

new_render = """                {summary?.recent_checks?.map((check) => (
                  <tr key={check.created_at} className="border-b dark:border-gray-700">
                    <td className="p-3">{check.reference}</td>
                    <td className={"p-3 font-medium text-" + check.verdict.toLowerCase() + "-600"}>
                      {t(check.verdict.toLowerCase())}
                    </td>
                    <td className="p-3">Rs. {check.amount}</td>
                    <td className="p-3">{check.reference}</td>
                    <td className="p-3">{check.created_at}</td>
                  </tr>
                ))}"""

assert old_render in content, 'Render not found'
content = content.replace(old_render, new_render)

with open('/e/PayProof/web/src/pages/DashboardPage.tsx', 'w') as f:
    f.write(content)
print('SUCCESS: File updated')
"