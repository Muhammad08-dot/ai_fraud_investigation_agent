'use client';

import { useState } from 'react';
import { SubjectInput } from '@/lib/types';

interface InvestigationFormProps {
  onSubmit: (subject: SubjectInput, depth: 'quick' | 'full') => void;
  isLoading: boolean;
}

export default function InvestigationForm({ onSubmit, isLoading }: InvestigationFormProps) {
  const [depth, setDepth] = useState<'quick' | 'full'>('full');
  const [subject, setSubject] = useState<SubjectInput>({
    businessName: '',
    address: '',
    ownerName: '',
    ein: '',
    licenseNumber: '',
    licenseType: '',
    phone: '',
    website: '',
    claimedYearsInOperation: undefined,
    claimedAnnualRevenue: undefined,
    state: '',
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(subject, depth);
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    setSubject(prev => ({
      ...prev,
      [name]: type === 'number' ? (value ? parseInt(value) : undefined) : value,
    }));
  };

  const loadSampleData = (type: 'suspicious' | 'legitimate') => {
    if (type === 'suspicious') {
      setSubject({
        businessName: 'Acme Solutions LLC',
        address: '123 Commerce St, Phoenix, AZ 85001',
        ownerName: 'Michael Johnson',
        ein: '12-3456789',
        licenseNumber: 'AZ-ROC-123456',
        licenseType: 'contractor',
        phone: '602-555-0100',
        website: 'https://acmesolutions.com',
        claimedYearsInOperation: 8,
        claimedAnnualRevenue: 2000000,
        state: 'AZ',
      });
    } else {
      setSubject({
        businessName: 'Premier Tech Services',
        address: '456 Corporate Blvd, Phoenix, AZ 85001',
        ownerName: 'Sarah Williams',
        ein: '98-7654321',
        licenseNumber: '',
        licenseType: '',
        phone: '602-555-0200',
        website: 'https://premiertechservices.com',
        claimedYearsInOperation: 5,
        claimedAnnualRevenue: 500000,
        state: 'AZ',
      });
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-lg p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-bold text-slate-800">Subject Information</h2>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => loadSampleData('suspicious')}
            className="text-xs px-3 py-1 bg-red-50 text-red-700 rounded-full hover:bg-red-100 transition"
          >
            Load Suspicious Sample
          </button>
          <button
            type="button"
            onClick={() => loadSampleData('legitimate')}
            className="text-xs px-3 py-1 bg-green-50 text-green-700 rounded-full hover:bg-green-100 transition"
          >
            Load Legitimate Sample
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Business Information */}
        <div className="space-y-4">
          <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide">
            Business Details
          </h3>
          
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Business Name *
            </label>
            <input
              type="text"
              name="businessName"
              value={subject.businessName || ''}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="e.g., Acme Solutions LLC"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Business Address *
            </label>
            <input
              type="text"
              name="address"
              value={subject.address || ''}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="e.g., 123 Main St, City, State ZIP"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                State
              </label>
              <input
                type="text"
                name="state"
                value={subject.state || ''}
                onChange={handleInputChange}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="e.g., AZ"
                maxLength={2}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                EIN
              </label>
              <input
                type="text"
                name="ein"
                value={subject.ein || ''}
                onChange={handleInputChange}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="XX-XXXXXXX"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Years in Operation
              </label>
              <input
                type="number"
                name="claimedYearsInOperation"
                value={subject.claimedYearsInOperation || ''}
                onChange={handleInputChange}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="0"
                min="0"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Annual Revenue ($)
              </label>
              <input
                type="number"
                name="claimedAnnualRevenue"
                value={subject.claimedAnnualRevenue || ''}
                onChange={handleInputChange}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="0"
                min="0"
              />
            </div>
          </div>
        </div>

        {/* Owner & License Information */}
        <div className="space-y-4">
          <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide">
            Owner & License Details
          </h3>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Owner Name
            </label>
            <input
              type="text"
              name="ownerName"
              value={subject.ownerName || ''}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="e.g., John Smith"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                License Number
              </label>
              <input
                type="text"
                name="licenseNumber"
                value={subject.licenseNumber || ''}
                onChange={handleInputChange}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="e.g., AZ-ROC-123456"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                License Type
              </label>
              <select
                name="licenseType"
                value={subject.licenseType || ''}
                onChange={handleInputChange}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">Select type...</option>
                <option value="contractor">Contractor</option>
                <option value="medical">Medical</option>
                <option value="financial">Financial</option>
                <option value="real_estate">Real Estate</option>
                <option value="insurance">Insurance</option>
                <option value="legal">Legal</option>
                <option value="other">Other</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Phone Number
            </label>
            <input
              type="tel"
              name="phone"
              value={subject.phone || ''}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="e.g., 555-123-4567"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Website
            </label>
            <input
              type="url"
              name="website"
              value={subject.website || ''}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="e.g., https://example.com"
            />
          </div>
        </div>
      </div>

      {/* Investigation Options */}
      <div className="mt-6 pt-6 border-t border-slate-200">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-semibold text-slate-700">Investigation Depth</h3>
            <p className="text-xs text-slate-500 mt-1">
              Quick runs 4 core tools; Full runs all 7 investigation tools
            </p>
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => setDepth('quick')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
                depth === 'quick'
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
              }`}
            >
              Quick (~30s)
            </button>
            <button
              type="button"
              onClick={() => setDepth('full')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
                depth === 'full'
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
              }`}
            >
              Full (~90s)
            </button>
          </div>
        </div>
      </div>

      {/* Submit Button */}
      <div className="mt-6">
        <button
          type="submit"
          disabled={isLoading || (!subject.businessName && !subject.ownerName && !subject.address)}
          className="w-full py-3 px-4 bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-semibold rounded-lg hover:from-blue-700 hover:to-indigo-700 focus:ring-4 focus:ring-blue-300 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
        >
          {isLoading ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                  fill="none"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
              </svg>
              Running Investigation...
            </span>
          ) : (
            'Start Investigation'
          )}
        </button>
      </div>
    </form>
  );
}
