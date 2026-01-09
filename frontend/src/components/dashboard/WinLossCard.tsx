'use client';

import { Card, CardHeader, CardTitle, CardContent, StatsCard } from '@/components/ui';
import { BarChart } from '@/components/charts';
import { formatPercent, formatCurrency } from '@/lib/utils';
import type { WinLossAnalysis } from '@/types';

interface WinLossCardProps {
  data: WinLossAnalysis;
}

export function WinLossCard({ data }: WinLossCardProps) {
  const chartData = [
    { name: 'Wins', value: data.wins, color: '#10b981' },
    { name: 'Losses', value: data.losses, color: '#ef4444' },
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle>Win/Loss Analysis</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-4 mb-6">
          <StatsCard
            title="Win Rate"
            value={`${(data.win_rate * 100).toFixed(1)}%`}
            variant={data.win_rate >= 0.5 ? 'success' : 'danger'}
          />
          <StatsCard
            title="Profit Factor"
            value={data.profit_factor.toFixed(2)}
            variant={data.profit_factor >= 1 ? 'success' : 'danger'}
          />
          <StatsCard
            title="Total PnL"
            value={formatCurrency(data.total_pnl_usdc)}
            variant={data.total_pnl_usdc >= 0 ? 'success' : 'danger'}
          />
          <StatsCard
            title="Total Positions"
            value={data.total_positions.toString()}
          />
        </div>

        <div className="grid grid-cols-2 gap-4 mb-6">
          <div className="text-center p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
            <p className="text-sm text-gray-500 dark:text-gray-400">Avg Win</p>
            <p className="text-xl font-bold text-green-600">{formatPercent(data.avg_win_pct)}</p>
            <p className="text-xs text-gray-500">{data.avg_hold_days_winners.toFixed(1)} days avg</p>
          </div>
          <div className="text-center p-4 bg-red-50 dark:bg-red-900/20 rounded-lg">
            <p className="text-sm text-gray-500 dark:text-gray-400">Avg Loss</p>
            <p className="text-xl font-bold text-red-600">{formatPercent(data.avg_loss_pct)}</p>
            <p className="text-xs text-gray-500">{data.avg_hold_days_losers.toFixed(1)} days avg</p>
          </div>
        </div>

        <BarChart data={chartData} height={200} />

        <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="text-gray-500">Best Trade:</span>
            <span className="ml-2 font-medium text-green-600">
              {formatCurrency(data.best_trade_pnl)}
            </span>
          </div>
          <div>
            <span className="text-gray-500">Worst Trade:</span>
            <span className="ml-2 font-medium text-red-600">
              {formatCurrency(data.worst_trade_pnl)}
            </span>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
