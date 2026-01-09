'use client';

import { Card, CardHeader, CardTitle, CardContent, Badge } from '@/components/ui';
import { BarChart } from '@/components/charts';
import { getRiskSizeColor } from '@/lib/utils';
import type { PositionSizingAnalysis } from '@/types';

interface PositionSizingCardProps {
  data: PositionSizingAnalysis;
}

export function PositionSizingCard({ data }: PositionSizingCardProps) {
  const sizeCategories = [
    { name: 'Micro (<1%)', key: 'micro', count: data.micro_count, winRate: data.micro_win_rate },
    { name: 'Small (1-5%)', key: 'small', count: data.small_count, winRate: data.small_win_rate },
    { name: 'Medium (5-10%)', key: 'medium', count: data.medium_count, winRate: data.medium_win_rate },
    { name: 'Large (10-25%)', key: 'large', count: data.large_count, winRate: data.large_win_rate },
    { name: 'Extreme (>25%)', key: 'extreme', count: data.extreme_count, winRate: data.extreme_win_rate },
  ];

  const chartData = sizeCategories.map((cat) => ({
    name: cat.name.split(' ')[0],
    value: cat.count,
    color: cat.key === 'micro' ? '#10b981' :
           cat.key === 'small' ? '#0ea5e9' :
           cat.key === 'medium' ? '#f59e0b' :
           cat.key === 'large' ? '#f97316' : '#ef4444',
  }));

  return (
    <Card>
      <CardHeader>
        <CardTitle>Position Sizing Distribution</CardTitle>
      </CardHeader>
      <CardContent>
        <BarChart data={chartData} height={200} />

        <div className="mt-6 space-y-3">
          {sizeCategories.map((cat) => (
            <div
              key={cat.key}
              className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800 rounded-lg"
            >
              <div className="flex items-center gap-3">
                <Badge className={getRiskSizeColor(cat.key.toUpperCase())}>
                  {cat.key.toUpperCase()}
                </Badge>
                <span className="text-sm text-gray-600 dark:text-gray-300">{cat.name}</span>
              </div>
              <div className="text-right">
                <p className="font-medium">{cat.count} positions</p>
                <p className="text-sm text-gray-500">
                  {(cat.winRate * 100).toFixed(0)}% win rate
                </p>
              </div>
            </div>
          ))}
        </div>

        {data.extreme_count > 5 && (
          <div className="mt-4 p-3 bg-red-50 dark:bg-red-900/20 rounded-lg border border-red-200 dark:border-red-800">
            <p className="text-sm text-red-700 dark:text-red-300">
              <strong>Warning:</strong> You have {data.extreme_count} extreme-sized positions.
              Consider capping position size at 10% of portfolio.
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
