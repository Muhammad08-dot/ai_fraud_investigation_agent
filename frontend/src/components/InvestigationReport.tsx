'use client';

import { InvestigationReport as ReportType } from '@/lib/types';
import RiskScoreGauge from './RiskScoreGauge';
import DimensionScores from './DimensionScores';
import RedFlagsList from './RedFlagsList';
import InvestigationTimeline from './InvestigationTimeline';

interface InvestigationReportProps {
  report: ReportType;
}

export default function InvestigationReport({ report }: InvestigationReportProps) {
  const getActionStyles = (action: string) => {
    switch (action) {
      case 'approve':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'review':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'decline_and_refer':
        return 'bg-orange-100 text-orange-800 border-orange-200';
      case 'immediate_decline':
        return 'bg-red-100 text-red-800 border-red-200';
      default:
        return 'bg-slate-100 text-slate-800 border-slate-200';
    }
  };

  const getActionLabel = (action: string) => {
    switch (action) {
      case 'approve':
        return '✓ APPROVE';
      case 'review':
        return '⚠ MANUAL REVIEW REQUIRED';
      case 'decline_and_refer':
        return '✗ DECLINE & REFER';
      case 'immediate_decline':
        return '🚨 IMMEDIATE DECLINE';
      default:
        return 'REVIEW';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-xl shadow-lg p-6 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">Fraud Risk Investigation Report</h1>
            <p className="text-slate-300 mt-1">
              Investigation ID: {report.investigationId}
            </p>
          </div>
          <div className="text-right text-sm text-slate-400">
            <p>Duration: {report.metadata.investigationDurationSeconds}s</p>
            <p>Tools: {report.metadata.toolsExecuted} | Calls: {report.metadata.toolCallsMade}</p>
            <p>{new Date(report.metadata.generatedAt).toLocaleString()}</p>
          </div>
        </div>

        {/* Subject Summary */}
        <div className="mt-4 pt-4 border-t border-slate-700">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
            {report.subject.businessName && (
              <div>
                <span className="text-slate-400">Business:</span>
                <p className="font-medium">{report.subject.businessName}</p>
              </div>
            )}
            {report.subject.ownerName && (
              <div>
                <span className="text-slate-400">Owner:</span>
                <p className="font-medium">{report.subject.ownerName}</p>
              </div>
            )}
            {report.subject.address && (
              <div>
                <span className="text-slate-400">Address:</span>
                <p className="font-medium truncate">{report.subject.address}</p>
              </div>
            )}
            {report.subject.licenseNumber && (
              <div>
                <span className="text-slate-400">License:</span>
                <p className="font-medium">{report.subject.licenseNumber}</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Risk Score & Recommendation */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Risk Score */}
        <div className="bg-white rounded-xl shadow-lg p-6 flex flex-col items-center justify-center">
          <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide mb-4">
            Overall Fraud Risk Score
          </h3>
          <RiskScoreGauge
            score={report.overallFraudScore}
            riskTier={report.riskTier}
            size="lg"
          />
        </div>

        {/* Recommendation */}
        <div className="md:col-span-2 bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide mb-4">
            Recommended Action
          </h3>
          <div
            className={`p-4 rounded-lg border-2 ${getActionStyles(report.recommendedAction)}`}
          >
            <p className="text-xl font-bold">
              {getActionLabel(report.recommendedAction)}
            </p>
          </div>

          <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide mt-6 mb-2">
            Executive Summary
          </h3>
          <p className="text-slate-700 leading-relaxed">
            {report.executiveSummary}
          </p>

          {/* Fraud Patterns */}
          {report.fraudPatternMatches.length > 0 && (
            <div className="mt-4">
              <h4 className="text-sm font-semibold text-slate-600 mb-2">
                Matching Fraud Patterns
              </h4>
              <div className="flex flex-wrap gap-2">
                {report.fraudPatternMatches.map((pattern, idx) => (
                  <div
                    key={idx}
                    className="bg-purple-100 border border-purple-200 rounded-lg px-3 py-2"
                  >
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-purple-800 text-sm">
                        {pattern.patternName}
                      </span>
                      <span className="text-xs bg-purple-200 text-purple-900 px-2 py-0.5 rounded-full">
                        {Math.round(pattern.historicalFraudRate * 100)}% fraud rate
                      </span>
                    </div>
                    <p className="text-xs text-purple-700 mt-1">
                      {pattern.patternDescription}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Dimension Scores & Red Flags */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <DimensionScores scores={report.dimensionScores} />
        <RedFlagsList redFlags={report.redFlags} />
      </div>

      {/* Investigation Timeline */}
      <InvestigationTimeline toolCalls={report.toolCallLog} />

      {/* Evidence Chain */}
      {report.evidenceChain.length > 0 && (
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-lg font-bold text-slate-800 mb-4">Evidence Chain</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-200">
                  <th className="text-left py-2 px-3 font-semibold text-slate-600">Type</th>
                  <th className="text-left py-2 px-3 font-semibold text-slate-600">Finding</th>
                  <th className="text-left py-2 px-3 font-semibold text-slate-600">Source</th>
                  <th className="text-left py-2 px-3 font-semibold text-slate-600">Tool Call</th>
                </tr>
              </thead>
              <tbody>
                {report.evidenceChain.map((evidence, idx) => (
                  <tr key={idx} className="border-b border-slate-100 hover:bg-slate-50">
                    <td className="py-2 px-3 capitalize">{evidence.type.replace(/_/g, ' ')}</td>
                    <td className="py-2 px-3 font-medium">{evidence.value}</td>
                    <td className="py-2 px-3 text-slate-600">{evidence.source}</td>
                    <td className="py-2 px-3">
                      <code className="text-xs bg-slate-100 px-2 py-1 rounded">
                        {evidence.toolCallId}
                      </code>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Legal Disclaimer */}
      <div className="bg-slate-100 rounded-xl p-6 text-sm text-slate-600">
        <h4 className="font-semibold text-slate-700 mb-2">⚖️ Legal Notice</h4>
        <p>{report.legalDisclaimer}</p>
      </div>
    </div>
  );
}
