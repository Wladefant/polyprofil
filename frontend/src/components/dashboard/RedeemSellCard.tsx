'use client';

import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui';
import { PieChart } from '@/components/charts';
import type { RedeemSellAnalysis } from '@/types';

interface RedeemSellCardProps {
  data: RedeemSellAnalysis;
}

export function RedeemSellCard({ data }: RedeemSellCardProps) {
  const pieData = [
    { name: 'Redeems', value: data.redeem_count, color: '#0ea5e9' },
    { name: 'Sells', value: data.sell_count, color: '#10b981' },
  ];

  const redeemPct = data.total_exits > 0 ? (data.redeem_count / data.total_exits * 100).toFixed(1) : '0';
  const sellPct = data.total_exits > 0 ? (data.sell_count / data.total_exits * 100).toFixed(1) : '0';

  return (
    <Card>
      <CardHeader>
        <CardTitle>Redeem vs Sell Behavior</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-4 mb-6">
          <div className="text-center p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
            <p className="text-3xl font-bold text-blue-600">{data.redeem_count}</p>
            <p className="text-sm text-gray-500">Redeems ({redeemPct}%)</p>
          </div>
          <div className="text-center p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
            <p className="text-3xl font-bold text-green-600">{data.sell_count}</p>
            <p className="text-sm text-gray-500">Sells ({sellPct}%)</p>
          </div>
        </div>

        <PieChart data={pieData} height={200} />

        <div className="mt-6 space-y-4">
          <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
            <div className="flex justify-between items-center">
              <span className="text-gray-600 dark:text-gray-300">Loss Redeems</span>
              <span className="font-medium text-red-600">{data.loss_redeems_count}</span>
            </div>
            <p className="text-xs text-gray-500 mt-1">
              Positions held to near-zero value
            </p>
          </div>

          <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
            <div className="flex justify-between items-center">
              <span className="text-gray-600 dark:text-gray-300">Avg Hold Time to Loss</span>
              <span className="font-medium">{data.avg_hold_time_to_loss.toFixed(1)} days</span>
            </div>
          </div>

          <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
            <div className="flex justify-between items-center">
              <span className="text-gray-600 dark:text-gray-300">Total Exits</span>
              <span className="font-medium">{data.total_exits}</span>
            </div>
          </div>
        </div>

        {data.loss_redeems_count > 10 && (
          <div className="mt-4 p-3 bg-amber-50 dark:bg-amber-900/20 rounded-lg border border-amber-200 dark:border-amber-800">
            <p className="text-sm text-amber-700 dark:text-amber-300">
              <strong>Note:</strong> You have {data.loss_redeems_count} positions that you held to near-zero.
              Consider implementing earlier exit strategies.
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
