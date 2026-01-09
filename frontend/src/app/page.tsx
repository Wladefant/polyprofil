'use client';

import { useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent, Button, Input, Select, Progress } from '@/components/ui';
import {
  WinLossCard,
  DrawdownRecoveryCard,
  PositionSizingCard,
  CategoryPerformanceCard,
  RedeemSellCard,
  RecommendationsCard,
  PortfolioSummary,
} from '@/components/dashboard';
import { useAnalytics, useGenerateReport } from '@/hooks';
import { getReportDownloadUrl } from '@/lib/api';
import { shortenAddress, getDatePresetLabel } from '@/lib/utils';
import type { DatePreset, ReportType } from '@/types';

const DATE_PRESETS = [
  { value: '3m', label: 'Last 3 months' },
  { value: '6m', label: 'Last 6 months' },
  { value: '1y', label: 'Last 1 year' },
  { value: '2y', label: 'Last 2 years' },
  { value: 'all', label: 'All time' },
];

const CATEGORIES = [
  { value: '', label: 'All Categories' },
  { value: 'Geopolitics', label: 'Geopolitics' },
  { value: 'Crypto', label: 'Crypto' },
  { value: 'Politics', label: 'Politics' },
  { value: 'Sports', label: 'Sports' },
  { value: 'Economics', label: 'Economics' },
  { value: 'Technology', label: 'Technology' },
  { value: 'Entertainment', label: 'Entertainment' },
];

export default function HomePage() {
  const [walletInput, setWalletInput] = useState('');
  const [walletAddress, setWalletAddress] = useState<string | null>(null);
  const [preset, setPreset] = useState<DatePreset>('1y');
  const [category, setCategory] = useState('');
  const [walletError, setWalletError] = useState('');

  const { data: analytics, isLoading, error, refetch } = useAnalytics(walletAddress, {
    preset,
    category: category || undefined,
  });

  const generateReport = useGenerateReport();

  const handleAnalyze = () => {
    // Validate wallet address
    const address = walletInput.trim();
    if (!address) {
      setWalletError('Please enter a wallet address');
      return;
    }
    if (!/^0x[a-fA-F0-9]{40}$/.test(address)) {
      setWalletError('Invalid wallet address format');
      return;
    }
    setWalletError('');
    setWalletAddress(address.toLowerCase());
  };

  const handleExport = async (type: ReportType) => {
    if (!walletAddress) return;

    try {
      const report = await generateReport.mutateAsync({
        wallet_address: walletAddress,
        report_type: type,
        date_range: { preset },
        category_filter: category || undefined,
      });

      // Poll for completion and download
      // For now, just show success
      alert(`Report generation started. Report ID: ${report.id}`);
    } catch (err) {
      console.error('Failed to generate report:', err);
    }
  };

  return (
    <div className="space-y-8">
      {/* Header Section */}
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
          Polymarket Profile Analyzer
        </h1>
        <p className="mt-2 text-gray-600 dark:text-gray-400">
          Analyze your trading behavior with detailed redemption patterns, position sizing, and drawdown recovery insights
        </p>
      </div>

      {/* Search Section */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-col md:flex-row gap-4">
            <div className="flex-1">
              <Input
                placeholder="Enter wallet address (0x...)"
                value={walletInput}
                onChange={(e) => setWalletInput(e.target.value)}
                error={walletError}
                onKeyDown={(e) => e.key === 'Enter' && handleAnalyze()}
              />
            </div>
            <div className="w-full md:w-48">
              <Select
                options={DATE_PRESETS}
                value={preset}
                onChange={(e) => setPreset(e.target.value as DatePreset)}
              />
            </div>
            <div className="w-full md:w-48">
              <Select
                options={CATEGORIES}
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              />
            </div>
            <Button onClick={handleAnalyze} isLoading={isLoading}>
              Analyze
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Loading State */}
      {isLoading && (
        <Card>
          <CardContent className="py-12">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto" />
              <p className="mt-4 text-gray-600 dark:text-gray-400">
                Fetching and analyzing trading data...
              </p>
              <p className="text-sm text-gray-500">This may take a few moments for large accounts</p>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Error State */}
      {error && (
        <Card>
          <CardContent className="py-12">
            <div className="text-center text-red-600">
              <p className="font-medium">Error loading analytics</p>
              <p className="text-sm mt-2">{(error as Error).message}</p>
              <Button variant="outline" className="mt-4" onClick={() => refetch()}>
                Retry
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Analytics Dashboard */}
      {analytics && (
        <div className="space-y-6">
          {/* Header with wallet info */}
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div>
              <h2 className="text-xl font-bold text-gray-900 dark:text-white">
                Analysis for {shortenAddress(analytics.wallet_address)}
              </h2>
              <p className="text-sm text-gray-500">
                {getDatePresetLabel(preset)} • {analytics.total_activities} activities
              </p>
            </div>
            <div className="flex gap-2">
              <Button variant="outline" size="sm" onClick={() => handleExport('JSON')}>
                Export JSON
              </Button>
              <Button variant="outline" size="sm" onClick={() => handleExport('CSV')}>
                Export CSV
              </Button>
            </div>
          </div>

          {/* Portfolio Summary */}
          <PortfolioSummary
            data={analytics.portfolio_heat}
            totalActivities={analytics.total_activities}
            walletAddress={analytics.wallet_address}
          />

          {/* Main Analytics Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <WinLossCard data={analytics.win_loss} />
            <DrawdownRecoveryCard data={analytics.drawdown_recovery} />
            <PositionSizingCard data={analytics.position_sizing} />
            <RedeemSellCard data={analytics.redeem_sell} />
          </div>

          {/* Category Performance - Full Width */}
          <CategoryPerformanceCard data={analytics.category_performance} />

          {/* Recommendations */}
          <RecommendationsCard recommendations={analytics.recommendations} />
        </div>
      )}

      {/* Empty State */}
      {!walletAddress && !isLoading && (
        <Card>
          <CardContent className="py-16">
            <div className="text-center">
              <div className="mx-auto w-16 h-16 bg-gray-100 dark:bg-gray-800 rounded-full flex items-center justify-center mb-4">
                <svg
                  className="w-8 h-8 text-gray-400"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                  />
                </svg>
              </div>
              <h3 className="text-lg font-medium text-gray-900 dark:text-white">
                Enter a wallet address to start
              </h3>
              <p className="mt-2 text-gray-500">
                Analyze any Polymarket trader's performance with detailed insights
              </p>
              <div className="mt-6 text-left max-w-md mx-auto">
                <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Features include:
                </p>
                <ul className="text-sm text-gray-500 space-y-1">
                  <li>• Win/loss analysis with profit factor</li>
                  <li>• Drawdown recovery patterns</li>
                  <li>• Position sizing distribution</li>
                  <li>• Redeem vs sell behavior</li>
                  <li>• Category performance breakdown</li>
                  <li>• Actionable recommendations</li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
