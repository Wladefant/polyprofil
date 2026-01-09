'use client';

import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui';
import { PieChart, BarChart } from '@/components/charts';
import { formatPercent } from '@/lib/utils';
import type { CategoryPerformance } from '@/types';

interface CategoryPerformanceCardProps {
  data: CategoryPerformance[];
}

const CATEGORY_COLORS: Record<string, string> = {
  'Geopolitics': '#ef4444',
  'Crypto': '#f59e0b',
  'Politics': '#0ea5e9',
  'Sports': '#10b981',
  'Economics': '#8b5cf6',
  'Technology': '#ec4899',
  'Entertainment': '#14b8a6',
  'Other': '#6b7280',
};

export function CategoryPerformanceCard({ data }: CategoryPerformanceCardProps) {
  // Filter to only primary categories (no subcategories)
  const primaryCategories = data.filter((c) => !c.subcategory);

  const pieData = primaryCategories.map((cat) => ({
    name: cat.category,
    value: cat.total_positions,
    color: CATEGORY_COLORS[cat.category] || '#6b7280',
  }));

  const barData = primaryCategories.map((cat) => ({
    name: cat.category,
    value: cat.win_rate * 100,
    color: CATEGORY_COLORS[cat.category] || '#6b7280',
  }));

  // Find best and worst categories
  const sortedByWinRate = [...primaryCategories].sort((a, b) => b.win_rate - a.win_rate);
  const bestCategory = sortedByWinRate[0];
  const worstCategory = sortedByWinRate[sortedByWinRate.length - 1];

  return (
    <Card>
      <CardHeader>
        <CardTitle>Category Performance</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-6 mb-6">
          <div>
            <h4 className="text-sm font-medium text-gray-500 mb-3">Position Distribution</h4>
            <PieChart data={pieData} height={200} />
          </div>
          <div>
            <h4 className="text-sm font-medium text-gray-500 mb-3">Win Rate by Category</h4>
            <BarChart data={barData} height={200} yAxisLabel="Win Rate %" />
          </div>
        </div>

        {bestCategory && worstCategory && (
          <div className="grid grid-cols-2 gap-4 mb-4">
            <div className="p-3 bg-green-50 dark:bg-green-900/20 rounded-lg">
              <p className="text-sm text-gray-500">Best Category</p>
              <p className="font-medium text-green-700 dark:text-green-300">{bestCategory.category}</p>
              <p className="text-sm text-green-600">{(bestCategory.win_rate * 100).toFixed(1)}% win rate</p>
            </div>
            <div className="p-3 bg-red-50 dark:bg-red-900/20 rounded-lg">
              <p className="text-sm text-gray-500">Worst Category</p>
              <p className="font-medium text-red-700 dark:text-red-300">{worstCategory.category}</p>
              <p className="text-sm text-red-600">{(worstCategory.win_rate * 100).toFixed(1)}% win rate</p>
            </div>
          </div>
        )}

        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-500">Detailed Breakdown</h4>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b dark:border-gray-700">
                  <th className="text-left py-2 font-medium">Category</th>
                  <th className="text-right py-2 font-medium">Positions</th>
                  <th className="text-right py-2 font-medium">Win Rate</th>
                  <th className="text-right py-2 font-medium">Avg Win</th>
                  <th className="text-right py-2 font-medium">Avg Loss</th>
                </tr>
              </thead>
              <tbody>
                {primaryCategories.map((cat) => (
                  <tr key={cat.category} className="border-b dark:border-gray-800">
                    <td className="py-2">
                      <span
                        className="inline-block w-3 h-3 rounded-full mr-2"
                        style={{ backgroundColor: CATEGORY_COLORS[cat.category] || '#6b7280' }}
                      />
                      {cat.category}
                    </td>
                    <td className="text-right py-2">{cat.total_positions}</td>
                    <td className="text-right py-2">{(cat.win_rate * 100).toFixed(1)}%</td>
                    <td className="text-right py-2 text-green-600">{formatPercent(cat.avg_win_pct)}</td>
                    <td className="text-right py-2 text-red-600">{formatPercent(cat.avg_loss_pct)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
