'use client';

import { StatsCard } from '@/components/ui';
import { formatCurrency } from '@/lib/utils';
import type { PortfolioHeatAnalysis } from '@/types';

interface PortfolioSummaryProps {
  data: PortfolioHeatAnalysis;
  totalActivities: number;
  walletAddress: string;
}

export function PortfolioSummary({ data, totalActivities, walletAddress }: PortfolioSummaryProps) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      <StatsCard
        title="Avg Portfolio Size"
        value={formatCurrency(data.avg_portfolio_usdc)}
        subtitle={data.is_small_account ? 'Small Account' : data.is_large_account ? 'Large Account' : 'Medium Account'}
      />
      <StatsCard
        title="Portfolio Range"
        value={`${formatCurrency(data.min_portfolio_usdc)} - ${formatCurrency(data.max_portfolio_usdc)}`}
        subtitle="Min to Max"
      />
      <StatsCard
        title="Volatility"
        value={formatCurrency(data.portfolio_volatility)}
        subtitle="Standard Deviation"
      />
      <StatsCard
        title="Total Activities"
        value={totalActivities.toString()}
        subtitle="In Analysis Period"
      />
    </div>
  );
}
