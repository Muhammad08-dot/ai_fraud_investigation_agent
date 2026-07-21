'use client';

import { useState, useEffect } from 'react';
import InvestigationForm from '@/components/InvestigationForm';
import InvestigationReport from '@/components/InvestigationReport';
import { InvestigationReport as ReportType, SubjectInput } from '@/lib/types';

interface InvestigationSummary {
  investigationId: string;
  status: string;
  overallFraudScore: number | null;
  riskTier: string | null;
  subject: {
    businessName: string | null;
    address: string | null;
    ownerName: string | null;
  } | null;
  redFlagCount: number;
  createdAt: string;
}

export default function Home() {
  const [isLoading, setIsLoading] = useState(false);
  const [report, setReport] = useState<ReportType | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [recentInvestigations, setRecentInvestigations] = useState<InvestigationSummary[]>([]);
  const [activeTab, setActiveTab] = useState<'new' | 'history'>('new');

  useEffect(() => {
    fetchRecentInvestigations();
  }, []);

  const fetchRecentInvestigations = async () => {
    try {
      const res = await fetch('/api/investigations?limit=10');
      if (res.ok) {
        const data = await res.json();
        setRecentInvestigations(data.investigations);
      }
    } catch (err) {
      console.error('Failed to fetch recent investigations:', err);
    }
  };

  const handleSubmit = async (subject: SubjectInput, depth: 'quick' | 'full') => {
    setIsLoading(true);
    setError(null);
    setReport(null);

    try {
      const res = await fetch('/api/investigate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          subject,
          options: { investigationDepth: depth },
        }),
      });

      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.error || 'Investigation failed');
      }

      const data = await res.json();
      setReport(data);
      fetchRecentInvestigations();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An unexpected error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  const loadInvestigation = async (investigationId: string) => {
    setIsLoading(true);
    setError(null);

    try {
      const res = await fetch(`/api/investigations/${investigationId}`);
      if (!res.ok) {
        throw new Error('Failed to load investigation');
      }
      const data = await res.json();
      setReport(data);
      setActiveTab('new');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load investigation');
    } finally {
      setIsLoading(false);
    }
  };

  const getRiskTierColor = (tier: string | null) => {
    switch (tier) {
      case 'Low':
        return 'bg-green-100 text-green-700';
      case 'Medium':
        return 'bg-yellow-100 text-yellow-700';
      case 'High':
        return 'bg-orange-100 text-orange-700';
      case 'Critical':
        return 'bg-red-100 text-red-700';
      default:
        return 'bg-slate-100 text-slate-700';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-100 to-slate-200">
      {/* Header */}
      <header className="bg-gradient-to-r from-blue-900 via-indigo-900 to-purple-900 text-white">
        <div className="max-w-7xl mx-auto px-4 py-8">
          <div className="flex items-center gap-4">
            <div className="w-14 h-14 bg-white/10 rounded-xl flex items-center justify-center">
              <span className="text-3xl">🔍</span>
            </div>
            <div>
              <h1 className="text-3xl font-bold">AI Fraud Investigation Agent</h1>
              <p className="text-blue-200 mt-1">
                Autonomous multi-tool investigation system for fraud detection
              </p>
            </div>
          </div>

          {/* Stats */}
          <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-white/10 rounded-lg p-4">
              <p className="text-blue-200 text-sm">Investigation Tools</p>
              <p className="text-2xl font-bold">7</p>
            </div>
            <div className="bg-white/10 rounded-lg p-4">
              <p className="text-blue-200 text-sm">Data Sources</p>
              <p className="text-2xl font-bold">15+</p>
            </div>
            <div className="bg-white/10 rounded-lg p-4">
              <p className="text-blue-200 text-sm">Fraud Patterns</p>
              <p className="text-2xl font-bold">8</p>
            </div>
            <div className="bg-white/10 rounded-lg p-4">
              <p className="text-blue-200 text-sm">Risk Dimensions</p>
              <p className="text-2xl font-bold">7</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Tab Navigation */}
        <div className="flex gap-2 mb-6">
          <button
            onClick={() => setActiveTab('new')}
            className={`px-6 py-2 rounded-lg font-medium transition ${
              activeTab === 'new'
                ? 'bg-white text-blue-700 shadow-md'
                : 'bg-transparent text-slate-600 hover:bg-white/50'
            }`}
          >
            New Investigation
          </button>
          <button
            onClick={() => setActiveTab('history')}
            className={`px-6 py-2 rounded-lg font-medium transition ${
              activeTab === 'history'
                ? 'bg-white text-blue-700 shadow-md'
                : 'bg-transparent text-slate-600 hover:bg-white/50'
            }`}
          >
            Investigation History ({recentInvestigations.length})
          </button>
        </div>

        {activeTab === 'new' ? (
          <>
            {/* Investigation Form */}
            {!report && (
              <div className="mb-8">
                <InvestigationForm onSubmit={handleSubmit} isLoading={isLoading} />
              </div>
            )}

            {/* Loading State */}
            {isLoading && (
              <div className="bg-white rounded-xl shadow-lg p-12 text-center">
                <div className="flex flex-col items-center">
                  <div className="w-16 h-16 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mb-4" />
                  <h3 className="text-xl font-bold text-slate-800">Investigation in Progress</h3>
                  <p className="text-slate-600 mt-2">
                    Running 7 specialized investigation tools...
                  </p>
                  <div className="mt-4 flex flex-wrap justify-center gap-2 text-sm">
                    <span className="px-3 py-1 bg-blue-50 text-blue-700 rounded-full">
                      🏢 Business Registration
                    </span>
                    <span className="px-3 py-1 bg-blue-50 text-blue-700 rounded-full">
                      📜 License Verification
                    </span>
                    <span className="px-3 py-1 bg-blue-50 text-blue-700 rounded-full">
                      🏠 Property Records
                    </span>
                    <span className="px-3 py-1 bg-blue-50 text-blue-700 rounded-full">
                      📷 Street View
                    </span>
                    <span className="px-3 py-1 bg-blue-50 text-blue-700 rounded-full">
                      ⚖️ Court Records
                    </span>
                    <span className="px-3 py-1 bg-blue-50 text-blue-700 rounded-full">
                      📰 Adverse Media
                    </span>
                    <span className="px-3 py-1 bg-blue-50 text-blue-700 rounded-full">
                      🔍 Cross-Reference
                    </span>
                  </div>
                </div>
              </div>
            )}

            {/* Error State */}
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-xl p-6 mb-8">
                <div className="flex items-center gap-3">
                  <span className="text-2xl">⚠️</span>
                  <div>
                    <h3 className="font-bold text-red-800">Investigation Failed</h3>
                    <p className="text-red-700">{error}</p>
                  </div>
                </div>
                <button
                  onClick={() => {
                    setError(null);
                    setReport(null);
                  }}
                  className="mt-4 px-4 py-2 bg-red-100 text-red-800 rounded-lg hover:bg-red-200 transition"
                >
                  Try Again
                </button>
              </div>
            )}

            {/* Report */}
            {report && !isLoading && (
              <>
                <div className="mb-4">
                  <button
                    onClick={() => setReport(null)}
                    className="px-4 py-2 bg-white text-slate-700 rounded-lg shadow hover:shadow-md transition flex items-center gap-2"
                  >
                    ← Start New Investigation
                  </button>
                </div>
                <InvestigationReport report={report} />
              </>
            )}
          </>
        ) : (
          /* Investigation History */
          <div className="bg-white rounded-xl shadow-lg overflow-hidden">
            <div className="p-6 border-b border-slate-200">
              <h2 className="text-xl font-bold text-slate-800">Recent Investigations</h2>
            </div>
            {recentInvestigations.length === 0 ? (
              <div className="p-12 text-center text-slate-500">
                <span className="text-4xl">📋</span>
                <p className="mt-2">No investigations yet. Start your first investigation above.</p>
              </div>
            ) : (
              <div className="divide-y divide-slate-100">
                {recentInvestigations.map((inv) => (
                  <div
                    key={inv.investigationId}
                    className="p-4 hover:bg-slate-50 cursor-pointer transition"
                    onClick={() => loadInvestigation(inv.investigationId)}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-3">
                          <span className="font-mono text-sm text-slate-500">
                            {inv.investigationId}
                          </span>
                          {inv.riskTier && (
                            <span
                              className={`text-xs px-2 py-1 rounded-full font-semibold ${getRiskTierColor(
                                inv.riskTier
                              )}`}
                            >
                              {inv.riskTier} ({inv.overallFraudScore})
                            </span>
                          )}
                          {inv.redFlagCount > 0 && (
                            <span className="text-xs px-2 py-1 bg-red-50 text-red-600 rounded-full">
                              {inv.redFlagCount} red flags
                            </span>
                          )}
                        </div>
                        <p className="font-medium text-slate-800 mt-1 truncate">
                          {inv.subject?.businessName || inv.subject?.ownerName || 'Unknown Subject'}
                        </p>
                        {inv.subject?.address && (
                          <p className="text-sm text-slate-500 truncate">{inv.subject.address}</p>
                        )}
                      </div>
                      <div className="text-right text-sm text-slate-400">
                        {new Date(inv.createdAt).toLocaleDateString()}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-slate-800 text-slate-400 py-8 mt-12">
        <div className="max-w-7xl mx-auto px-4 text-center text-sm">
          <p>AI Fraud Investigation Agent v1.0</p>
          <p className="mt-2">
            This system is for investigative assistance purposes only. All findings should be reviewed
            by qualified professionals before adverse action is taken.
          </p>
        </div>
      </footer>
    </div>
  );
}
