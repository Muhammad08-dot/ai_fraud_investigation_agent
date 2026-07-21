from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict, Any, Tuple
from datetime import datetime

# Subject input types
class SubjectInput(BaseModel):
    businessName: Optional[str] = None
    address: Optional[str] = None
    ownerName: Optional[str] = None
    ein: Optional[str] = None
    licenseNumber: Optional[str] = None
    licenseType: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    claimedYearsInOperation: Optional[int] = None
    claimedAnnualRevenue: Optional[float] = None
    state: Optional[str] = None

# Investigation options
class InvestigationOptions(BaseModel):
    investigationDepth: Literal['quick', 'full'] = 'full'
    maxToolCalls: int = 10
    outputFormat: Literal['json', 'pdf', 'markdown'] = 'json'
    includeRawData: bool = True
    streamProgress: bool = False

# Tool result types
class BusinessRegistrationResult(BaseModel):
    found: bool
    registrationStatus: str
    registeredName: Optional[str] = None
    registeredAddress: Optional[str] = None
    registrationDate: Optional[str] = None
    jurisdiction: Optional[str] = None
    entityType: Optional[str] = None
    registeredAgent: Optional[str] = None
    officers: List[str] = Field(default_factory=list)
    einMatch: Optional[bool] = None
    discrepancies: List[str] = Field(default_factory=list)
    rawData: Dict[str, Any] = Field(default_factory=dict)
    source: str
    confidence: float

class DisciplinaryAction(BaseModel):
    date: str
    action: str
    reason: str
    source: str

class LicenseVerificationResult(BaseModel):
    found: bool
    licenseStatus: str
    actualHolderName: Optional[str] = None
    actualExpiry: Optional[str] = None
    actualScope: Optional[str] = None
    disciplinaryActions: List[DisciplinaryAction] = Field(default_factory=list)
    nameMatch: Optional[bool] = None
    scopeMatch: Optional[bool] = None
    discrepancies: List[str] = Field(default_factory=list)
    rawData: Dict[str, Any] = Field(default_factory=dict)
    source: str
    confidence: float

class SaleRecord(BaseModel):
    date: str
    price: float
    buyer: Optional[str] = None
    seller: Optional[str] = None

class PropertyRecordsResult(BaseModel):
    addressValid: bool
    addressDeliverable: bool
    propertyType: str
    recordedOwner: Optional[str] = None
    ownerMatch: Optional[bool] = None
    assessedUse: Optional[str] = None
    saleHistory: List[SaleRecord] = Field(default_factory=list)
    taxStatus: Optional[str] = None
    neighboringBusinesses: List[str] = Field(default_factory=list)
    uspsClassification: Optional[str] = None
    coordinates: Optional[Tuple[float, float]] = None
    discrepancies: List[str] = Field(default_factory=list)
    rawData: Dict[str, Any] = Field(default_factory=dict)
    source: str
    confidence: float

class StreetViewResult(BaseModel):
    imageryAvailable: bool
    imageDate: Optional[str] = None
    physicalDescription: str
    businessSignageFound: bool
    propertyTypeObserved: str
    matchesClaimedType: bool
    googlePlacesListed: bool
    placesRating: Optional[float] = None
    placesReviewCount: Optional[int] = None
    placesCategory: Optional[str] = None
    notableObservations: List[str] = Field(default_factory=list)
    visionAnalysisRaw: Optional[str] = None
    imageUrls: List[str] = Field(default_factory=list)
    discrepancies: List[str] = Field(default_factory=list)
    confidence: float

class CourtCase(BaseModel):
    caseNumber: str
    caseType: str
    filingDate: str
    court: str
    parties: List[str]
    status: str
    outcome: Optional[str] = None
    fraudRelated: bool
    sourceUrl: Optional[str] = None

class EnforcementAction(BaseModel):
    actionId: str
    date: str
    type: str
    description: str
    penalties: Optional[str] = None
    source: str

class BankruptcyRecord(BaseModel):
    caseNumber: str
    chapter: str
    filingDate: str
    status: str
    debtor: str
    court: str

class CourtRecordsResult(BaseModel):
    ofacMatch: bool
    samExcluded: bool
    federalCases: List[CourtCase] = Field(default_factory=list)
    secActions: List[EnforcementAction] = Field(default_factory=list)
    ftcActions: List[EnforcementAction] = Field(default_factory=list)
    bankruptcyFilings: List[BankruptcyRecord] = Field(default_factory=list)
    stateCases: List[CourtCase] = Field(default_factory=list)
    totalCasesFound: int
    fraudRelatedCases: int
    mostRecentCaseDate: Optional[str] = None
    caseSummary: str
    discrepancies: List[str] = Field(default_factory=list)
    rawData: Dict[str, Any] = Field(default_factory=dict)
    sources: List[str] = Field(default_factory=list)
    confidence: float

class NewsArticle(BaseModel):
    title: str
    source: str
    date: str
    url: str
    snippet: str
    sentiment: Literal['positive', 'negative', 'neutral']
    relevanceScore: float

class ReviewSummary(BaseModel):
    averageRating: float
    totalReviews: int
    positivePercentage: float
    negativePercentage: float
    recentTrend: Literal['improving', 'declining', 'stable']

class AdverseMediaResult(BaseModel):
    newsArticles: List[NewsArticle] = Field(default_factory=list)
    adverseNewsCount: int
    cfpbComplaints: int
    bbbRating: Optional[str] = None
    bbbComplaintCount: int
    websiteSafeBrowsingStatus: str
    domainRegistrationDate: Optional[str] = None
    domainAgeDays: Optional[int] = None
    domainOwnerMatch: Optional[bool] = None
    waybackFirstSeen: Optional[str] = None
    digitalFootprintScore: float
    socialMediaPresence: Dict[str, bool] = Field(default_factory=dict)
    reviewSummary: Optional[ReviewSummary] = None
    sentimentOverall: str
    notableAdverseFindings: List[str] = Field(default_factory=list)
    discrepancies: List[str] = Field(default_factory=list)
    rawData: Dict[str, Any] = Field(default_factory=dict)
    confidence: float

class Inconsistency(BaseModel):
    type: str
    description: str
    sources: List[str]
    severity: Literal['low', 'medium', 'high', 'critical']

class FraudPattern(BaseModel):
    patternName: str
    patternDescription: str
    matchingIndicators: List[str] = Field(default_factory=list)
    historicalFraudRate: float
    confidence: float

class DimensionScores(BaseModel):
    identityIntegrity: float
    addressLegitimacy: float
    licenseValidity: float
    legalHistory: float
    digitalAuthenticity: float
    businessLegitimacy: float
    networkRisk: float

class RedFlagItem(BaseModel):
    id: str
    severity: Literal['low', 'medium', 'high', 'critical']
    category: str
    description: str
    evidenceRefs: List[str] = Field(default_factory=list)
    fraudPattern: Optional[str] = None

class ToolCallRecord(BaseModel):
    id: str
    tool: str
    toolNumber: int
    input: Dict[str, Any] = Field(default_factory=dict)
    output: Dict[str, Any] = Field(default_factory=dict)
    startedAt: str
    completedAt: Optional[str] = None
    status: Literal['pending', 'running', 'completed', 'failed']
    errorMessage: Optional[str] = None

class Finding(BaseModel):
    type: str
    value: str
    source: str
    toolCallId: str
    confidence: float

class InvestigationMetadata(BaseModel):
    investigationDurationSeconds: float
    toolsExecuted: int
    completedAt: str
    engineVersion: str

class InvestigationReport(BaseModel):
    investigationId: str
    subject: SubjectInput
    overallFraudScore: float
    riskTier: Literal['Low', 'Medium', 'High', 'Critical']
    riskTierColor: str
    dimensionScores: DimensionScores
    redFlags: List[RedFlagItem] = Field(default_factory=list)
    fraudPatternMatches: List[FraudPattern] = Field(default_factory=list)
    recommendedAction: str
    executiveSummary: str
    toolCallLog: List[ToolCallRecord] = Field(default_factory=list)
    evidenceChain: List[Finding] = Field(default_factory=list)
    metadata: InvestigationMetadata
    legalDisclaimer: str
