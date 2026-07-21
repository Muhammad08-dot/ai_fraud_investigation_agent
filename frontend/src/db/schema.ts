import { pgTable, text, timestamp, integer, jsonb, real, boolean, uuid } from 'drizzle-orm/pg-core';

// Subject input for investigation
export const subjects = pgTable('subjects', {
  id: uuid('id').primaryKey().defaultRandom(),
  businessName: text('business_name'),
  address: text('address'),
  ownerName: text('owner_name'),
  ein: text('ein'),
  licenseNumber: text('license_number'),
  licenseType: text('license_type'),
  phone: text('phone'),
  website: text('website'),
  claimedYearsInOperation: integer('claimed_years_in_operation'),
  claimedAnnualRevenue: integer('claimed_annual_revenue'),
  state: text('state'),
  createdAt: timestamp('created_at').defaultNow().notNull(),
});

// Main investigation record
export const investigations = pgTable('investigations', {
  id: uuid('id').primaryKey().defaultRandom(),
  investigationId: text('investigation_id').notNull().unique(),
  subjectId: uuid('subject_id').references(() => subjects.id).notNull(),
  status: text('status').notNull().default('pending'), // pending, running, completed, failed
  overallFraudScore: real('overall_fraud_score'),
  riskTier: text('risk_tier'), // Low, Medium, High, Critical
  
  // Dimension scores (0-100)
  identityIntegrityScore: real('identity_integrity_score'),
  addressLegitimacyScore: real('address_legitimacy_score'),
  licenseValidityScore: real('license_validity_score'),
  legalHistoryScore: real('legal_history_score'),
  digitalAuthenticityScore: real('digital_authenticity_score'),
  businessLegitimacyScore: real('business_legitimacy_score'),
  networkRiskScore: real('network_risk_score'),
  
  executiveSummary: text('executive_summary'),
  recommendedAction: text('recommended_action'),
  
  // Metadata
  durationSeconds: real('duration_seconds'),
  toolsExecuted: integer('tools_executed'),
  toolCallsMade: integer('tool_calls_made'),
  dataSourcesQueried: integer('data_sources_queried'),
  
  startedAt: timestamp('started_at'),
  completedAt: timestamp('completed_at'),
  createdAt: timestamp('created_at').defaultNow().notNull(),
});

// Tool call records for audit trail
export const toolCalls = pgTable('tool_calls', {
  id: uuid('id').primaryKey().defaultRandom(),
  investigationId: uuid('investigation_id').references(() => investigations.id).notNull(),
  toolCallId: text('tool_call_id').notNull(),
  toolName: text('tool_name').notNull(),
  toolNumber: integer('tool_number').notNull(),
  status: text('status').notNull().default('pending'), // pending, running, completed, failed
  input: jsonb('input'),
  output: jsonb('output'),
  findingsCount: integer('findings_count'),
  redFlagsCount: integer('red_flags_count'),
  latencyMs: integer('latency_ms'),
  errorMessage: text('error_message'),
  startedAt: timestamp('started_at'),
  completedAt: timestamp('completed_at'),
  createdAt: timestamp('created_at').defaultNow().notNull(),
});

// Red flags discovered during investigation
export const redFlags = pgTable('red_flags', {
  id: uuid('id').primaryKey().defaultRandom(),
  investigationId: uuid('investigation_id').references(() => investigations.id).notNull(),
  flagId: text('flag_id').notNull(),
  severity: text('severity').notNull(), // low, medium, high, critical
  category: text('category').notNull(), // identity, address, license, legal, digital, business, network
  description: text('description').notNull(),
  evidenceRefs: jsonb('evidence_refs'), // Array of tool call IDs
  fraudPattern: text('fraud_pattern'),
  createdAt: timestamp('created_at').defaultNow().notNull(),
});

// Fraud pattern matches
export const fraudPatternMatches = pgTable('fraud_pattern_matches', {
  id: uuid('id').primaryKey().defaultRandom(),
  investigationId: uuid('investigation_id').references(() => investigations.id).notNull(),
  patternName: text('pattern_name').notNull(),
  patternDescription: text('pattern_description'),
  confidence: real('confidence').notNull(),
  matchingIndicators: jsonb('matching_indicators'),
  historicalFraudRate: real('historical_fraud_rate'),
  createdAt: timestamp('created_at').defaultNow().notNull(),
});

// Evidence items
export const evidenceItems = pgTable('evidence_items', {
  id: uuid('id').primaryKey().defaultRandom(),
  investigationId: uuid('investigation_id').references(() => investigations.id).notNull(),
  toolCallId: text('tool_call_id').notNull(),
  evidenceType: text('evidence_type').notNull(),
  source: text('source').notNull(),
  finding: text('finding').notNull(),
  rawData: jsonb('raw_data'),
  isDiscrepancy: boolean('is_discrepancy').default(false),
  relatedFlagIds: jsonb('related_flag_ids'),
  createdAt: timestamp('created_at').defaultNow().notNull(),
});

// Type exports
export type Subject = typeof subjects.$inferSelect;
export type NewSubject = typeof subjects.$inferInsert;
export type Investigation = typeof investigations.$inferSelect;
export type NewInvestigation = typeof investigations.$inferInsert;
export type ToolCall = typeof toolCalls.$inferSelect;
export type NewToolCall = typeof toolCalls.$inferInsert;
export type RedFlag = typeof redFlags.$inferSelect;
export type NewRedFlag = typeof redFlags.$inferInsert;
export type FraudPatternMatch = typeof fraudPatternMatches.$inferSelect;
export type EvidenceItem = typeof evidenceItems.$inferSelect;
