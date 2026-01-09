'use client';

import { Card, CardHeader, CardTitle, CardContent, Badge } from '@/components/ui';
import { BarChart } from '@/components/charts';
import type { DrawdownRecoveryAnalysis } from '@/types';

interface DrawdownRecoveryCardProps {
  data: DrawdownRecoveryAnalysis;
}

export function DrawdownRecoveryCard({ data }: DrawdownRecoveryCardProps) {
  const recoveryRate = (data.recovery_win_rate * 100).toFixed(1);
  const over50Rate = (data.positions_over_50pct_drawdown_recovery_rate * 100).toFixed(1);

  const chartData = [
    { name: 'Recovered & Won', value: data.recovered_and_won_count, color: '#10b981' },
    { name: 'Severe Loss', value: data.severe_loss_count, color: '#ef4444' },
    {
      name: 'Other',
      value: data.total_positions_analyzed - data.recovered_and_won_count - data.severe_loss_count,
      color: '#6b7280'
    },
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle>Drawdown Recovery Analysis</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="mb-6 p-4 bg-amber-50 dark:bg-amber-900/20 rounded-lg border border-amber-200 dark:border-amber-800">
          <div className="flex items-center justify-between mb-2">
            <span className="font-medium text-amber-800 dark:text-amber-200">Critical Insight</span>
            <Badge variant="warning">Important</Badge>
          </div>
          <p className="text-sm text-amber-700 dark:text-amber-300">
            When positions drop 50%+, only <strong>{over50Rate}%</strong> eventually recover and win.
          </p>
          <p className="text-sm text-amber-700 dark:text-amber-300 mt-1">
            Recommended stop-loss: <strong>{data.recommended_stop_loss}%</strong>
          </p>
        </div>

        <div className="grid grid-cols-3 gap-4 mb-6">
          <div className="text-center">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {data.total_positions_analyzed}
            </p>
            <p className="text-sm text-gray-500">Positions Analyzed</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-green-600">{recoveryRate}%</p>
            <p className="text-sm text-gray-500">Recovery Win Rate</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-red-600">{data.severe_loss_count}</p>
            <p className="text-sm text-gray-500">Severe Losses</p>
          </div>
        </div>

        <BarChart data={chartData} height={200} />

        <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
          <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
            <p className="text-gray-500 dark:text-gray-400">Avg Drawdown (Winners)</p>
            <p className="font-medium">{data.avg_drawdown_for_winners.toFixed(1)}%</p>
          </div>
          <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
            <p className="text-gray-500 dark:text-gray-400">Avg Drawdown (Losers)</p>
            <p className="font-medium">{data.avg_drawdown_for_losers.toFixed(1)}%</p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
