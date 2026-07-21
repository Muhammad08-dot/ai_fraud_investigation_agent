import uuid
import time
import random
from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Any, Optional
from .schemas import (
    SubjectInput,
    BusinessRegistrationResult,
    LicenseVerificationResult,
    DisciplinaryAction,
    PropertyRecordsResult,
    SaleRecord,
    StreetViewResult,
    CourtRecordsResult,
    CourtCase,
    EnforcementAction,
    BankruptcyRecord,
    AdverseMediaResult,
    NewsArticle,
    ReviewSummary
)

# 1. BUSINESS REGISTRATION MOCK DATA
MOCK_REGISTRATIONS = {
    'acme solutions': {
        'found': True,
        'registrationStatus': 'active',
        'registeredName': 'ACME SOLUTIONS LLC',
        'registeredAddress': '456 Corporate Blvd, Phoenix, AZ 85001',
        'registrationDate': '2023-11-15',
        'jurisdiction': 'Arizona',
        'entityType': 'Limited Liability Company',
        'registeredAgent': 'Arizona Registered Agents Inc.',
        'officers': ['John Smith', 'Jane Doe'],
        'discrepancies': ['Registered address differs from claimed operational address'],
        'source': 'OpenCorporates API',
        'confidence': 0.85,
    },
    'phoenix contractors': {
        'found': True,
        'registrationStatus': 'suspended',
        'registeredName': 'PHOENIX CONTRACTORS INC',
        'registrationDate': '2019-03-22',
        'jurisdiction': 'Arizona',
        'entityType': 'Corporation',
        'officers': ['Michael Johnson'],
        'discrepancies': ['Business status is SUSPENDED'],
        'source': 'Arizona Secretary of State',
        'confidence': 0.95,
    }
}

def check_business_registration(subject: SubjectInput) -> Tuple[BusinessRegistrationResult, str]:
    tool_call_id = f"TC-001-{str(uuid.uuid4())[:8]}"
    time.sleep(0.8 + random.random() * 0.5)
    
    search_key = (subject.businessName or "").lower()
    mock_data = None
    for key, val in MOCK_REGISTRATIONS.items():
        if key in search_key:
            mock_data = val
            break
            
    if mock_data:
        discrepancies = list(mock_data.get('discrepancies', []))
        
        # Check for address mismatch
        if subject.address and mock_data.get('registeredAddress'):
            claimed_part = subject.address.split(',')[0].strip().lower()
            reg_part = mock_data['registeredAddress'].split(',')[0].strip().lower()
            if claimed_part not in reg_part and reg_part not in claimed_part:
                discrepancies.append('Claimed address does not match registered address')
                
        # Check for owner mismatch
        if subject.ownerName and mock_data.get('officers'):
            owner_lower = subject.ownerName.lower()
            if not any(owner_lower in o.lower() for o in mock_data['officers']):
                discrepancies.append(f'Owner name "{subject.ownerName}" not found in registered officers')
                
        result = BusinessRegistrationResult(
            found=True,
            registrationStatus=mock_data.get('registrationStatus', 'active'),
            registeredName=mock_data.get('registeredName'),
            registeredAddress=mock_data.get('registeredAddress'),
            registrationDate=mock_data.get('registrationDate'),
            jurisdiction=mock_data.get('jurisdiction') or subject.state or 'Unknown',
            entityType=mock_data.get('entityType') or 'Unknown',
            registeredAgent=mock_data.get('registeredAgent'),
            officers=mock_data.get('officers', []),
            einMatch=random.random() > 0.3 if subject.ein else None,
            discrepancies=discrepancies,
            rawData={
                'apiResponse': mock_data,
                'searchQuery': subject.businessName,
                'timestamp': datetime.utcnow().isoformat() + "Z"
            },
            source=mock_data.get('source', 'OpenCorporates API'),
            confidence=mock_data.get('confidence', 0.8)
        )
        return result, tool_call_id
        
    # Random generation
    is_found = random.random() > 0.4
    if not is_found:
        result = BusinessRegistrationResult(
            found=False,
            registrationStatus='not_found',
            discrepancies=['Business not found in any registration database'],
            rawData={
                'searchQuery': subject.businessName,
                'searchState': subject.state,
                'timestamp': datetime.utcnow().isoformat() + "Z"
            },
            source='State registries (All)',
            confidence=0.85
        )
        return result, tool_call_id
        
    # Generate random found business
    status = 'active' if random.random() > 0.15 else ('suspended' if random.random() > 0.5 else 'inactive')
    discrepancies = []
    if status != 'active':
        discrepancies.append(f'Business status is {status.upper()}')
        
    officers = [subject.ownerName] if subject.ownerName and random.random() > 0.2 else []
    if subject.ownerName and not officers:
        discrepancies.append(f'Owner name "{subject.ownerName}" not found in registered officers')
        
    reg_address = subject.address or "123 Business Rd, Phoenix, AZ 85002"
    if subject.address and random.random() > 0.3:
        reg_address = "999 Alternative St, Phoenix, AZ 85003"
        discrepancies.append('Claimed address does not match registered address')
        
    reg_date = (datetime.utcnow() - timedelta(days=int(random.random() * 3000))).strftime('%Y-%m-%d')
    
    result = BusinessRegistrationResult(
        found=True,
        registrationStatus=status,
        registeredName=f"{subject.businessName.upper() if subject.businessName else 'GENERIC BUSINESS'} LLC",
        registeredAddress=reg_address,
        registrationDate=reg_date,
        jurisdiction=subject.state or 'Arizona',
        entityType='Limited Liability Company',
        registeredAgent='Registered Agents Inc.',
        officers=officers if officers else ['Jane Doe', 'Bob Johnson'],
        einMatch=random.random() > 0.1 if subject.ein else None,
        discrepancies=discrepancies,
        rawData={
            'generated': True,
            'timestamp': datetime.utcnow().isoformat() + "Z"
        },
        source='State Corporate Database',
        confidence=0.8
    )
    return result, tool_call_id


# 2. LICENSE VERIFICATION MOCK DATA
MOCK_LICENSES = {
    'AZ-ROC': {
        'found': True,
        'licenseStatus': 'active',
        'actualHolderName': 'John Smith',
        'actualExpiry': '2026-12-31',
        'actualScope': 'General Contractor - Residential',
        'disciplinaryActions': [],
        'source': 'Arizona Registrar of Contractors',
        'confidence': 0.95,
    },
    'NPI': {
        'found': True,
        'licenseStatus': 'active',
        'actualHolderName': 'Dr. Sarah Johnson MD',
        'actualExpiry': '2025-06-30',
        'actualScope': 'Internal Medicine',
        'disciplinaryActions': [],
        'source': 'NPPES NPI Registry',
        'confidence': 0.98,
    },
    'FINRA': {
        'found': True,
        'licenseStatus': 'revoked',
        'actualHolderName': 'Robert Williams',
        'actualExpiry': '2022-03-15',
        'actualScope': 'Investment Advisor',
        'disciplinaryActions': [
            DisciplinaryAction(
                date='2022-03-01',
                action='License Revocation',
                reason='Unauthorized trading in client accounts',
                source='FINRA BrokerCheck'
            )
        ],
        'source': 'FINRA BrokerCheck',
        'confidence': 0.99,
    }
}

def verify_professional_license(subject: SubjectInput) -> Tuple[LicenseVerificationResult, str]:
    tool_call_id = f"TC-002-{str(uuid.uuid4())[:8]}"
    time.sleep(0.6 + random.random() * 0.4)
    
    license_num = subject.licenseNumber or ""
    mock_data = None
    for prefix, val in MOCK_LICENSES.items():
        if license_num.upper().startswith(prefix):
            mock_data = val
            break
            
    if mock_data:
        discrepancies = []
        name_match = True
        if subject.ownerName and mock_data.get('actualHolderName'):
            name_match = subject.ownerName.lower() in mock_data['actualHolderName'].lower()
            if not name_match:
                discrepancies.append(f"License holder \"{mock_data['actualHolderName']}\" does not match claimed owner \"{subject.ownerName}\"")
                
        if mock_data.get('licenseStatus') != 'active':
            discrepancies.append(f"License is {mock_data.get('licenseStatus')}")
            
        disc_actions = mock_data.get('disciplinaryActions', [])
        if disc_actions:
            discrepancies.append(f"{len(disc_actions)} disciplinary action(s) on record")
            
        result = LicenseVerificationResult(
            found=True,
            licenseStatus=mock_data.get('licenseStatus', 'active'),
            actualHolderName=mock_data.get('actualHolderName'),
            actualExpiry=mock_data.get('actualExpiry'),
            actualScope=mock_data.get('actualScope'),
            disciplinaryActions=disc_actions,
            nameMatch=name_match,
            scopeMatch=True,
            discrepancies=discrepancies,
            rawData={
                'licenseNumber': subject.licenseNumber,
                'searchTimestamp': datetime.utcnow().isoformat() + "Z",
                'apiResponse': {k: (v if k != 'disciplinaryActions' else [dict(a) for a in v]) for k, v in mock_data.items()}
            },
            source=mock_data.get('source', 'License Verification API'),
            confidence=mock_data.get('confidence', 0.9)
        )
        return result, tool_call_id
        
    # Generate random license result
    if not subject.licenseNumber:
        result = LicenseVerificationResult(
            found=False,
            licenseStatus='not_searched',
            disciplinaryActions=[],
            discrepancies=['No license number provided'],
            rawData={},
            source='State Licensing Boards',
            confidence=1.0
        )
        return result, tool_call_id
        
    is_found = random.random() > 0.3
    if not is_found:
        result = LicenseVerificationResult(
            found=False,
            licenseStatus='not_found',
            disciplinaryActions=[],
            discrepancies=[f"License number \"{subject.licenseNumber}\" not found in registry"],
            rawData={'searchQuery': subject.licenseNumber},
            source='Professional Registry Database',
            confidence=0.85
        )
        return result, tool_call_id
        
    status = 'active' if random.random() > 0.2 else 'expired'
    discrepancies = []
    if status != 'active':
        discrepancies.append(f"License status is {status.upper()}")
        
    name_match = random.random() > 0.2
    actual_holder = subject.ownerName or "Jane Doe"
    if not name_match:
        actual_holder = "Different Holder LLC"
        discrepancies.append(f"License holder \"{actual_holder}\" does not match claimed owner \"{subject.ownerName}\"")
        
    result = LicenseVerificationResult(
        found=True,
        licenseStatus=status,
        actualHolderName=actual_holder,
        actualExpiry=(datetime.utcnow() + timedelta(days=int(random.random() * 365) * (-1 if status == 'expired' else 1))).strftime('%Y-%m-%d'),
        actualScope=subject.licenseType or 'Professional Practice License',
        disciplinaryActions=[],
        nameMatch=name_match,
        scopeMatch=True,
        discrepancies=discrepancies,
        rawData={'licenseNumber': subject.licenseNumber, 'generated': True},
        source='State Professional Licensing Board',
        confidence=0.9
    )
    return result, tool_call_id


# 3. PROPERTY RECORDS MOCK DATA
MOCK_PROPERTIES = {
    '123 commerce st': {
        'addressValid': True,
        'addressDeliverable': True,
        'propertyType': 'residential',
        'recordedOwner': 'James Thompson',
        'assessedUse': 'Single Family Residential',
        'taxStatus': 'current',
        'neighboringBusinesses': [
            'ABC Services LLC', 'XYZ Holdings', 'Quick Cash Loans', 'Best Insurance Co',
            'Premier Solutions', 'Alpha Consulting', 'Beta Industries', 'Gamma Corp',
            'Delta Enterprises', 'Epsilon Group', 'Zeta Partners', 'Eta Ventures',
            'Theta Capital', 'Iota Management'
        ],
        'uspsClassification': 'Residential',
        'coordinates': (33.4484, -112.0740),
        'source': 'Maricopa County Assessor',
        'confidence': 0.95,
    },
    '456 corporate blvd': {
        'addressValid': True,
        'addressDeliverable': True,
        'propertyType': 'commercial',
        'recordedOwner': 'Corporate Plaza Holdings LLC',
        'assessedUse': 'Commercial Office',
        'taxStatus': 'current',
        'neighboringBusinesses': ['Tech Solutions Inc', 'Legal Services Group'],
        'uspsClassification': 'Commercial',
        'coordinates': (33.4500, -112.0700),
        'source': 'Maricopa County Assessor',
        'confidence': 0.95,
    },
    '789 vacant': {
        'addressValid': True,
        'addressDeliverable': False,
        'propertyType': 'vacant_lot',
        'recordedOwner': 'State of Arizona',
        'assessedUse': 'Vacant Land',
        'taxStatus': 'exempt',
        'neighboringBusinesses': [],
        'uspsClassification': 'Unknown',
        'coordinates': (33.4520, -112.0680),
        'source': 'Maricopa County Assessor',
        'confidence': 0.90,
    }
}

def lookup_property_records(subject: SubjectInput) -> Tuple[PropertyRecordsResult, str]:
    tool_call_id = f"TC-003-{str(uuid.uuid4())[:8]}"
    time.sleep(0.7 + random.random() * 0.6)
    
    address = (subject.address or "").lower()
    mock_data = None
    for key, val in MOCK_PROPERTIES.items():
        if key in address:
            mock_data = val
            break
            
    if mock_data:
        discrepancies = []
        if mock_data.get('propertyType') == 'residential':
            discrepancies.append('Property is classified as residential but claimed as business location')
        elif mock_data.get('propertyType') == 'vacant_lot':
            discrepancies.append('Address corresponds to a vacant lot')
            
        owner_match = True
        if subject.ownerName and mock_data.get('recordedOwner'):
            owner_match = subject.ownerName.lower() in mock_data['recordedOwner'].lower()
            if not owner_match:
                discrepancies.append(f"Property owner \"{mock_data['recordedOwner']}\" does not match claimed owner \"{subject.ownerName}\"")
                
        neighbor_businesses = mock_data.get('neighboringBusinesses', [])
        if len(neighbor_businesses) > 10:
            discrepancies.append(f"{len(neighbor_businesses)} other businesses registered at this address (potential virtual office)")
            
        sale_history = []
        if random.random() > 0.7:
            sale_date = (datetime.utcnow() - timedelta(days=int(random.random() * 180))).strftime('%Y-%m-%d')
            sale_history.append(
                SaleRecord(
                    date=sale_date,
                    price=150000.0 + random.random() * 500000.0,
                    buyer=mock_data.get('recordedOwner'),
                    seller='Previous Owner LLC'
                )
            )
            discrepancies.append('Property was recently sold (within 6 months)')
            
        result = PropertyRecordsResult(
            addressValid=mock_data.get('addressValid', True),
            addressDeliverable=mock_data.get('addressDeliverable', True),
            propertyType=mock_data.get('propertyType', 'unknown'),
            recordedOwner=mock_data.get('recordedOwner'),
            ownerMatch=owner_match,
            assessedUse=mock_data.get('assessedUse'),
            saleHistory=sale_history,
            taxStatus=mock_data.get('taxStatus'),
            neighboringBusinesses=neighbor_businesses,
            uspsClassification=mock_data.get('uspsClassification'),
            coordinates=mock_data.get('coordinates'),
            discrepancies=discrepancies,
            rawData={
                'searchAddress': subject.address,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'apiResponse': mock_data
            },
            source=mock_data.get('source', 'Property Records API'),
            confidence=mock_data.get('confidence', 0.85)
        )
        return result, tool_call_id
        
    # Generate random property records
    if not subject.address:
        result = PropertyRecordsResult(
            addressValid=False,
            addressDeliverable=False,
            propertyType='unknown',
            saleHistory=[],
            neighboringBusinesses=[],
            discrepancies=['No address provided for property lookup'],
            rawData={'timestamp': datetime.utcnow().isoformat() + "Z"},
            source='N/A',
            confidence=1.0
        )
        return result, tool_call_id
        
    is_valid = random.random() > 0.15
    prop_type = random.choice(['commercial', 'residential', 'mixed-use', 'industrial'])
    discrepancies = []
    if not is_valid:
        discrepancies.append('Address not found in USPS database')
    elif prop_type == 'residential' and random.random() > 0.5:
        discrepancies.append('Property is residential but claimed as commercial business address')
        
    neighbor_count = int(random.random() * 15)
    neighbors = [f"Business {i + 1} LLC" for i in range(neighbor_count)]
    if neighbor_count > 10:
        discrepancies.append(f"{neighbor_count} businesses at this address (possible virtual office hub)")
        
    result = PropertyRecordsResult(
        addressValid=is_valid,
        addressDeliverable=is_valid,
        propertyType=prop_type,
        recordedOwner=subject.ownerName or 'Unknown Owner',
        ownerMatch=random.random() > 0.3,
        assessedUse='Commercial' if prop_type == 'commercial' else 'Residential',
        saleHistory=[],
        taxStatus='current' if random.random() > 0.1 else 'delinquent',
        neighboringBusinesses=neighbors,
        uspsClassification='Deliverable' if is_valid else 'Not Found',
        coordinates=(33.45 + random.random() * 0.1, -112.07 + random.random() * 0.1),
        discrepancies=discrepancies,
        rawData={'searchAddress': subject.address, 'generated': True},
        source='Property Records API',
        confidence=0.85 if is_valid else 0.6
    )
    return result, tool_call_id


# 4. STREET VIEW MOCK DATA
MOCK_STREET_VIEWS = {
    '123 commerce st': {
        'imageryAvailable': True,
        'imageDate': '2024-03-15',
        'physicalDescription': 'Single-story residential home with attached garage. White siding, brown roof, small front yard with grass. No visible commercial signage or business indicators. Residential mailbox at curb.',
        'businessSignageFound': False,
        'propertyTypeObserved': 'single_family_home',
        'matchesClaimedType': False,
        'googlePlacesListed': False,
        'notableObservations': [
            'Property appears to be a private residence',
            'No commercial signage visible',
            'No parking lot or business entrance',
            'Residential neighborhood setting',
        ],
        'confidence': 0.92,
    },
    '456 corporate blvd': {
        'imageryAvailable': True,
        'imageDate': '2024-05-22',
        'physicalDescription': 'Modern 3-story office building with glass facade. Professional signage directory at entrance. Designated parking area visible. Well-maintained landscaping.',
        'businessSignageFound': True,
        'propertyTypeObserved': 'office_building',
        'matchesClaimedType': True,
        'googlePlacesListed': True,
        'placesRating': 4.2,
        'placesReviewCount': 47,
        'placesCategory': 'Business Center',
        'notableObservations': [
            'Professional office building',
            'Multiple business signs visible',
            'Adequate parking facilities',
        ],
        'confidence': 0.95,
    },
    '789 vacant': {
        'imageryAvailable': True,
        'imageDate': '2023-11-08',
        'physicalDescription': 'Empty lot with sparse vegetation. Chain-link fencing around perimeter. No structures visible. Appears to be undeveloped land.',
        'businessSignageFound': False,
        'propertyTypeObserved': 'vacant_lot',
        'matchesClaimedType': False,
        'googlePlacesListed': False,
        'notableObservations': [
            'Lot is completely vacant',
            'No buildings or structures',
            'Cannot be a legitimate business address',
        ],
        'confidence': 0.98,
    }
}

def analyze_street_view(subject: SubjectInput) -> Tuple[StreetViewResult, str]:
    tool_call_id = f"TC-004-{str(uuid.uuid4())[:8]}"
    time.sleep(1.2 + random.random() * 0.8)
    
    address = (subject.address or "").lower()
    mock_data = None
    for key, val in MOCK_STREET_VIEWS.items():
        if key in address:
            mock_data = val
            break
            
    if mock_data:
        discrepancies = []
        if not mock_data.get('businessSignageFound'):
            discrepancies.append('No business signage visible at claimed address')
        if not mock_data.get('matchesClaimedType'):
            discrepancies.append(f"Property type observed ({mock_data.get('propertyTypeObserved')}) does not match claimed business type")
        if not mock_data.get('googlePlacesListed') and subject.claimedYearsInOperation and subject.claimedYearsInOperation > 2:
            discrepancies.append('Business not listed in Google Places despite claiming years of operation')
            
        result = StreetViewResult(
            imageryAvailable=mock_data.get('imageryAvailable', True),
            imageDate=mock_data.get('imageDate'),
            physicalDescription=mock_data.get('physicalDescription', 'Unable to analyze'),
            businessSignageFound=mock_data.get('businessSignageFound', False),
            propertyTypeObserved=mock_data.get('propertyTypeObserved', 'unknown'),
            matchesClaimedType=mock_data.get('matchesClaimedType', False),
            googlePlacesListed=mock_data.get('googlePlacesListed', False),
            placesRating=mock_data.get('placesRating'),
            placesReviewCount=mock_data.get('placesReviewCount'),
            placesCategory=mock_data.get('placesCategory'),
            notableObservations=mock_data.get('notableObservations', []),
            visionAnalysisRaw=f"Vision AI Analysis: {mock_data.get('physicalDescription')}",
            imageUrls=[f"https://maps.googleapis.com/maps/api/streetview?location={subject.address}&size=600x400"],
            discrepancies=discrepancies,
            confidence=mock_data.get('confidence', 0.85)
        )
        return result, tool_call_id
        
    # Generate random street view result
    if not subject.address:
        result = StreetViewResult(
            imageryAvailable=False,
            physicalDescription='No address provided for street view analysis',
            businessSignageFound=False,
            propertyTypeObserved='unknown',
            matchesClaimedType=False,
            googlePlacesListed=False,
            notableObservations=[],
            imageUrls=[],
            discrepancies=['No address provided'],
            confidence=0.0
        )
        return result, tool_call_id
        
    has_imagery = random.random() > 0.1
    has_signage = random.random() > 0.4
    matches_claim = random.random() > 0.3
    is_listed = random.random() > 0.4
    observed = random.choice(['office_building', 'retail_storefront', 'warehouse', 'residential', 'mixed_use'])
    
    discrepancies = []
    if not has_signage:
        discrepancies.append('No visible business signage')
    if not matches_claim:
        discrepancies.append(f"Observed property type ({observed}) differs from expected")
    if not is_listed and subject.claimedYearsInOperation and subject.claimedYearsInOperation > 1:
        discrepancies.append('Business not found in Google Places')
        
    desc_map = {
        'office_building': 'Multi-story commercial office building with professional appearance',
        'retail_storefront': 'Street-level retail space in commercial strip',
        'warehouse': 'Industrial warehouse building with loading dock',
        'residential': 'Residential property - single family home',
        'mixed_use': 'Mixed-use building with retail ground floor',
    }
    
    result = StreetViewResult(
        imageryAvailable=has_imagery,
        imageDate='2024-01-15' if has_imagery else None,
        physicalDescription=desc_map.get(observed, 'Unable to determine'),
        businessSignageFound=has_signage,
        propertyTypeObserved=observed,
        matchesClaimedType=matches_claim,
        googlePlacesListed=is_listed,
        placesRating=3.5 + random.random() * 1.5 if is_listed else None,
        placesReviewCount=int(random.random() * 100) if is_listed else None,
        placesCategory='Local Business' if is_listed else None,
        notableObservations=['Potential inconsistencies detected'] if discrepancies else ['Property appears consistent with claims'],
        visionAnalysisRaw=desc_map.get(observed),
        imageUrls=[f"https://maps.googleapis.com/maps/api/streetview?location={subject.address}&size=600x400"] if has_imagery else [],
        discrepancies=discrepancies,
        confidence=0.8 if has_imagery else 0.3
    )
    return result, tool_call_id


# 5. COURT RECORDS MOCK DATA
MOCK_COURT_RECORDS = {
    'john smith': {
        'ofacMatch': False,
        'samExcluded': False,
        'federalCases': [],
        'secActions': [],
        'ftcActions': [],
        'bankruptcyFilings': [],
        'stateCases': [
            {
                'caseNumber': 'CV-2021-0847',
                'caseType': 'civil',
                'filingDate': '2021-06-15',
                'court': 'Maricopa County Superior Court',
                'parties': ['John Smith', 'ABC Corp'],
                'status': 'closed',
                'outcome': 'Settled',
                'fraudRelated': False,
            }
        ],
        'totalCasesFound': 1,
        'fraudRelatedCases': 0,
        'caseSummary': 'One civil case found - contract dispute, settled without fraud findings.',
        'sources': ['CourtListener', 'Maricopa County Records'],
        'confidence': 0.85,
    },
    'robert williams': {
        'ofacMatch': False,
        'samExcluded': True,
        'federalCases': [
            {
                'caseNumber': 'CR-2022-0123',
                'caseType': 'criminal',
                'filingDate': '2022-01-10',
                'court': 'US District Court - Arizona',
                'parties': ['United States', 'Robert Williams'],
                'status': 'closed',
                'outcome': 'Guilty plea - Wire Fraud',
                'fraudRelated': True,
                'sourceUrl': 'https://pacer.uscourts.gov/case/CR-2022-0123'
            }
        ],
        'secActions': [
            {
                'actionId': 'SEC-EA-2022-1847',
                'date': '2022-02-15',
                'type': 'Cease and Desist',
                'description': 'Unauthorized sale of unregistered securities',
                'penalties': '$250,000 fine, industry bar',
                'source': 'SEC EDGAR'
            }
        ],
        'ftcActions': [],
        'bankruptcyFilings': [
            {
                'caseNumber': 'BK-2023-0456',
                'chapter': 'Chapter 7',
                'filingDate': '2023-03-20',
                'status': 'discharged',
                'debtor': 'Robert Williams',
                'court': 'US Bankruptcy Court - Arizona'
            }
        ],
        'totalCasesFound': 3,
        'fraudRelatedCases': 2,
        'mostRecentCaseDate': '2023-03-20',
        'caseSummary': 'Serious fraud history: Federal criminal conviction for wire fraud, SEC enforcement action, and recent bankruptcy filing.',
        'sources': ['PACER', 'SEC EDGAR', 'SAM.gov Exclusions'],
        'confidence': 0.98,
    },
    'michael johnson': {
        'ofacMatch': False,
        'samExcluded': False,
        'federalCases': [],
        'secActions': [],
        'ftcActions': [
            {
                'actionId': 'FTC-2023-0789',
                'date': '2023-08-01',
                'type': 'Consumer Protection Action',
                'description': 'Deceptive business practices in home improvement services',
                'penalties': 'Consent order, $50,000 restitution',
                'source': 'FTC Actions Database'
            }
        ],
        'bankruptcyFilings': [],
        'stateCases': [],
        'totalCasesFound': 1,
        'fraudRelatedCases': 1,
        'mostRecentCaseDate': '2023-08-01',
        'caseSummary': 'FTC enforcement action for deceptive business practices. Subject required to pay consumer restitution.',
        'sources': ['FTC Actions Database'],
        'confidence': 0.90,
    }
}

def search_court_records(subject: SubjectInput) -> Tuple[CourtRecordsResult, str]:
    tool_call_id = f"TC-005-{str(uuid.uuid4())[:8]}"
    time.sleep(1.0 + random.random() * 0.8)
    
    search_name = (subject.ownerName or "").lower()
    mock_data = None
    for name, val in MOCK_COURT_RECORDS.items():
        if name in search_name or search_name in name:
            mock_data = val
            break
            
    if mock_data:
        discrepancies = []
        if mock_data.get('samExcluded'):
            discrepancies.append('Subject is EXCLUDED from federal contracting (SAM.gov)')
        if mock_data.get('ofacMatch'):
            discrepancies.append('CRITICAL: Subject matches OFAC SDN sanctions list')
        if mock_data.get('fraudRelatedCases', 0) > 0:
            discrepancies.append(f"{mock_data['fraudRelatedCases']} fraud-related case(s) found")
        if mock_data.get('bankruptcyFilings'):
            discrepancies.append(f"{len(mock_data['bankruptcyFilings'])} bankruptcy filing(s) on record")
            
        result = CourtRecordsResult(
            ofacMatch=mock_data.get('ofacMatch', False),
            samExcluded=mock_data.get('samExcluded', False),
            federalCases=[CourtCase(**c) for c in mock_data.get('federalCases', [])],
            secActions=[EnforcementAction(**a) for a in mock_data.get('secActions', [])],
            ftcActions=[EnforcementAction(**a) for a in mock_data.get('ftcActions', [])],
            bankruptcyFilings=[BankruptcyRecord(**b) for b in mock_data.get('bankruptcyFilings', [])],
            stateCases=[CourtCase(**c) for c in mock_data.get('stateCases', [])],
            totalCasesFound=mock_data.get('totalCasesFound', 0),
            fraudRelatedCases=mock_data.get('fraudRelatedCases', 0),
            mostRecentCaseDate=mock_data.get('mostRecentCaseDate'),
            caseSummary=mock_data.get('caseSummary', 'No significant findings.'),
            discrepancies=discrepancies,
            rawData={
                'searchedNames': [subject.ownerName, subject.businessName],
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'apiResponses': {k: (v if k not in ['federalCases', 'secActions', 'ftcActions', 'bankruptcyFilings', 'stateCases'] else [dict(x) for x in v]) for k, v in mock_data.items()}
            },
            sources=mock_data.get('sources', ['CourtListener']),
            confidence=mock_data.get('confidence', 0.85)
        )
        return result, tool_call_id
        
    # Generate random court records
    if not subject.ownerName and not subject.businessName:
        result = CourtRecordsResult(
            ofacMatch=False,
            samExcluded=False,
            totalCasesFound=0,
            fraudRelatedCases=0,
            caseSummary='Insufficient information provided for court records search.',
            discrepancies=['No name provided for court records search'],
            rawData={'note': 'No search criteria provided'},
            sources=[],
            confidence=0.0
        )
        return result, tool_call_id
        
    has_cases = random.random() > 0.7
    discrepancies = []
    if not has_cases:
        result = CourtRecordsResult(
            ofacMatch=False,
            samExcluded=False,
            totalCasesFound=0,
            fraudRelatedCases=0,
            caseSummary='No court records found for the subject.',
            discrepancies=[],
            rawData={
                'searchedNames': [subject.ownerName, subject.businessName],
                'databasesSearched': ['PACER', 'CourtListener', 'OFAC', 'SAM.gov', 'State Courts'],
                'timestamp': datetime.utcnow().isoformat() + "Z"
            },
            sources=['PACER', 'CourtListener', 'OFAC SDN', 'SAM.gov'],
            confidence=0.85
        )
        return result, tool_call_id
        
    # Generate civil state cases
    case_count = int(random.random() * 3) + 1
    state_cases = []
    for i in range(case_count):
        fraud_rel = random.random() > 0.7
        year = datetime.utcnow().year - int(random.random() * 5)
        case_no = f"CV-{year}-{str(int(random.random()*9999)).zfill(4)}"
        state_cases.append(
            CourtCase(
                caseNumber=case_no,
                caseType='civil',
                filingDate=f"{year}-06-15",
                court=f"{subject.state or 'State'} Superior Court",
                parties=[subject.ownerName or 'Unknown', 'Other Party'],
                status='closed' if random.random() > 0.3 else 'open',
                outcome='Settled' if random.random() > 0.5 else 'Judgment',
                fraudRelated=fraud_rel
            )
        )
        if fraud_rel:
            discrepancies.append('Prior fraud-related civil case found')
            
    fraud_count = len([c for c in state_cases if c.fraudRelated])
    
    result = CourtRecordsResult(
        ofacMatch=False,
        samExcluded=random.random() > 0.95,
        federalCases=[],
        secActions=[],
        ftcActions=[],
        bankruptcyFilings=[],
        stateCases=state_cases,
        totalCasesFound=case_count,
        fraudRelatedCases=fraud_count,
        mostRecentCaseDate=state_cases[0].filingDate if state_cases else None,
        caseSummary=f"{case_count} civil case(s) found. {fraud_count} potentially fraud-related.",
        discrepancies=discrepancies,
        rawData={
            'searchedNames': [subject.ownerName, subject.businessName],
            'timestamp': datetime.utcnow().isoformat() + "Z"
        },
        sources=['CourtListener', 'State Court Records'],
        confidence=0.8
    )
    return result, tool_call_id


# 6. ADVERSE MEDIA MOCK DATA
MOCK_MEDIA = {
    'acme solutions': {
        'newsArticles': [
            NewsArticle(
                title='Local Contractor Faces Consumer Complaints',
                source='Phoenix Business Journal',
                date='2024-06-15',
                url='https://example.com/article1',
                snippet='Multiple homeowners report unfinished work and difficulty reaching Acme Solutions...',
                sentiment='negative',
                relevanceScore=0.85
            )
        ],
        'adverseNewsCount': 1,
        'cfpbComplaints': 3,
        'bbbRating': 'F',
        'bbbComplaintCount': 12,
        'websiteSafeBrowsingStatus': 'safe',
        'domainRegistrationDate': '2024-10-15',
        'domainAgeDays': 45,
        'domainOwnerMatch': False,
        'waybackFirstSeen': '2024-10-20',
        'digitalFootprintScore': 0.15,
        'socialMediaPresence': {'linkedin': False, 'facebook': False, 'twitter': False},
        'sentimentOverall': 'negative',
        'notableAdverseFindings': [
            'Domain registered only 45 days ago',
            'Website not found in Wayback Machine before October 2024',
            'F rating with Better Business Bureau',
            '12 BBB complaints in past 12 months'
        ],
        'confidence': 0.88,
    },
    'phoenix contractors': {
        'newsArticles': [
            NewsArticle(
                title='Phoenix Contractor Charged with Fraud',
                source='Arizona Republic',
                date='2023-11-20',
                url='https://example.com/article2',
                snippet='State Attorney General files charges against Phoenix Contractors for taking deposits without completing work...',
                sentiment='negative',
                relevanceScore=0.95
            ),
            NewsArticle(
                title='Consumer Alert: Contractor Scam Warning',
                source='ABC15 News',
                date='2023-12-01',
                url='https://example.com/article3',
                snippet='Authorities warn consumers about Phoenix Contractors after multiple fraud reports...',
                sentiment='negative',
                relevanceScore=0.92
            )
        ],
        'adverseNewsCount': 2,
        'cfpbComplaints': 0,
        'bbbRating': 'NR',
        'bbbComplaintCount': 0,
        'websiteSafeBrowsingStatus': 'malicious',
        'domainRegistrationDate': '2022-05-10',
        'domainAgeDays': 950,
        'domainOwnerMatch': None,
        'digitalFootprintScore': 0.4,
        'socialMediaPresence': {'linkedin': False, 'facebook': True, 'twitter': False},
        'sentimentOverall': 'negative',
        'notableAdverseFindings': [
            'Multiple news articles about fraud charges',
            'Website flagged as malicious by Google Safe Browsing',
            'No BBB listing despite claiming local presence'
        ],
        'confidence': 0.92,
    }
}

def scan_adverse_media(subject: SubjectInput) -> Tuple[AdverseMediaResult, str]:
    tool_call_id = f"TC-006-{str(uuid.uuid4())[:8]}"
    time.sleep(0.9 + random.random() * 0.7)
    
    business_name = (subject.businessName or "").lower()
    mock_data = None
    for key, val in MOCK_MEDIA.items():
        if key in business_name:
            mock_data = val
            break
            
    if mock_data:
        discrepancies = []
        if mock_data.get('domainAgeDays') and subject.claimedYearsInOperation:
            claimed_days = subject.claimedYearsInOperation * 365
            if mock_data['domainAgeDays'] < claimed_days * 0.5:
                discrepancies.append(f"Domain registered {mock_data['domainAgeDays']} days ago but business claims {subject.claimedYearsInOperation} years of operation")
                
        if mock_data.get('websiteSafeBrowsingStatus') == 'malicious':
            discrepancies.append('Website flagged as malicious by Google Safe Browsing')
        if mock_data.get('bbbRating') == 'F':
            discrepancies.append('F rating with Better Business Bureau')
        if mock_data.get('adverseNewsCount', 0) > 0:
            discrepancies.append(f"{mock_data['adverseNewsCount']} adverse news article(s) found")
        if mock_data.get('digitalFootprintScore', 0) < 0.3:
            discrepancies.append('Very limited digital footprint for claimed business history')
            
        result = AdverseMediaResult(
            newsArticles=mock_data.get('newsArticles', []),
            adverseNewsCount=mock_data.get('adverseNewsCount', 0),
            cfpbComplaints=mock_data.get('cfpbComplaints', 0),
            bbbRating=mock_data.get('bbbRating'),
            bbbComplaintCount=mock_data.get('bbbComplaintCount', 0),
            websiteSafeBrowsingStatus=mock_data.get('websiteSafeBrowsingStatus', 'unknown'),
            domainRegistrationDate=mock_data.get('domainRegistrationDate'),
            domainAgeDays=mock_data.get('domainAgeDays'),
            domainOwnerMatch=mock_data.get('domainOwnerMatch'),
            waybackFirstSeen=mock_data.get('waybackFirstSeen'),
            digitalFootprintScore=mock_data.get('digitalFootprintScore', 0.5),
            socialMediaPresence=mock_data.get('socialMediaPresence', {}),
            sentimentOverall=mock_data.get('sentimentOverall', 'neutral'),
            notableAdverseFindings=mock_data.get('notableAdverseFindings', []),
            discrepancies=discrepancies,
            rawData={
                'searchQuery': subject.businessName,
                'website': subject.website,
                'timestamp': datetime.utcnow().isoformat() + "Z",
                'apiResponses': {k: (v if k not in ['newsArticles'] else [dict(x) for x in v]) for k, v in mock_data.items()}
            },
            confidence=mock_data.get('confidence', 0.8)
        )
        return result, tool_call_id
        
    # Generate random adverse media result
    if not subject.businessName and not subject.website:
        result = AdverseMediaResult(
            newsArticles=[],
            adverseNewsCount=0,
            cfpbComplaints=0,
            bbbComplaintCount=0,
            websiteSafeBrowsingStatus='unknown',
            digitalFootprintScore=0.0,
            socialMediaPresence={},
            sentimentOverall='none',
            notableAdverseFindings=[],
            discrepancies=['Insufficient information for media scan'],
            rawData={'note': 'No business name or website provided'},
            confidence=0.0
        )
        return result, tool_call_id
        
    has_adverse = random.random() > 0.7
    has_web = bool(subject.website)
    discrepancies = []
    articles = []
    findings = []
    
    if has_adverse:
        articles.append(
            NewsArticle(
                title='Consumer Reports Issues About Local Business',
                source='Local News',
                date='2024-03-15',
                url='https://example.com/news',
                snippet='Several consumers have reported issues...',
                sentiment='negative',
                relevanceScore=0.7
            )
        )
        findings.append('Adverse news coverage found')
        discrepancies.append('Negative media coverage detected')
        
    domain_days = None
    owner_match = None
    if has_web:
        domain_days = int(random.random() * 2000)
        owner_match = random.random() > 0.3
        if subject.claimedYearsInOperation and domain_days < subject.claimedYearsInOperation * 200:
            discrepancies.append('Domain age inconsistent with claimed years in operation')
            findings.append('Website appears newer than claimed business history')
        if not owner_match:
            discrepancies.append('Domain registrant does not match business owner')
            
    digital_score = 0.3 + random.random() * 0.6
    socials = {'linkedin': random.random() > 0.4, 'facebook': random.random() > 0.3, 'twitter': random.random() > 0.6}
    
    if digital_score < 0.4 and subject.claimedYearsInOperation and subject.claimedYearsInOperation > 3:
        discrepancies.append('Limited digital presence for established business')
        
    bbb_rat = random.choice(['A+', 'A', 'B', 'C', 'F', 'NR'])
    bbb_complaints = int(random.random() * 20) + 5 if bbb_rat == 'F' else int(random.random() * 5)
    if bbb_rat == 'F':
        discrepancies.append('Poor BBB rating')
        findings.append(f"BBB Rating: {bbb_rat} with {bbb_complaints} complaints")
        
    reviews = ReviewSummary(
        averageRating=2.5 + random.random() * 2.5,
        totalReviews=int(random.random() * 200),
        positivePercentage=40.0 + random.random() * 50.0,
        negativePercentage=10.0 + random.random() * 30.0,
        recentTrend=random.choice(['stable', 'declining', 'improving'])
    )
    
    reg_date_str = None
    wayback_str = None
    if has_web:
        reg_date = datetime.utcnow() - timedelta(days=domain_days)
        reg_date_str = reg_date.strftime('%Y-%m-%d')
        wayback_str = (reg_date + timedelta(days=30)).strftime('%Y-%m-%d')
        
    result = AdverseMediaResult(
        newsArticles=articles,
        adverseNewsCount=len(articles),
        cfpbComplaints=int(random.random() * 5),
        bbbRating=bbb_rat,
        bbbComplaintCount=bbb_complaints,
        websiteSafeBrowsingStatus='malicious' if random.random() > 0.95 else 'safe',
        domainRegistrationDate=reg_date_str,
        domainAgeDays=domain_days,
        domainOwnerMatch=owner_match,
        waybackFirstSeen=wayback_str,
        digitalFootprintScore=digital_score,
        socialMediaPresence=socials,
        reviewSummary=reviews,
        sentimentOverall='negative' if has_adverse else ('positive' if digital_score > 0.6 else 'mixed'),
        notableAdverseFindings=findings,
        discrepancies=discrepancies,
        rawData={
            'searchQuery': subject.businessName,
            'website': subject.website,
            'timestamp': datetime.utcnow().isoformat() + "Z"
        },
        confidence=0.75
    )
    return result, tool_call_id
