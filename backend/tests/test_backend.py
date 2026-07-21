import unittest
import os
import sys
import json

# Ensure project root is in sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.schemas import SubjectInput, InvestigationReport
from backend.app.tools import (
    check_business_registration,
    verify_professional_license,
    lookup_property_records,
    analyze_street_view,
    search_court_records,
    scan_adverse_media
)
from backend.app.agent import run_investigation, calculate_dimension_scores, calculate_overall_score
from backend.app.db import save_investigation, get_investigation, get_investigations, get_fallback_path

class TestFraudInvestigationBackend(unittest.TestCase):
    
    def setUp(self):
        # Setup mock subject
        self.subject = SubjectInput(
            businessName="Acme Solutions",
            ownerName="John Smith",
            address="123 Commerce St, Phoenix, AZ 85001",
            ein="12-3456789",
            licenseNumber="AZ-ROC-123456",
            licenseType="General Contractor",
            phone="602-555-0199",
            website="https://acmesolutions.com",
            claimedYearsInOperation=5,
            claimedAnnualRevenue=1000000.0,
            state="AZ"
        )

    def test_subject_validation(self):
        """Test that SubjectInput validation works correctly."""
        self.assertEqual(self.subject.businessName, "Acme Solutions")
        self.assertEqual(self.subject.claimedYearsInOperation, 5)

    def test_mock_tools(self):
        """Test each of the 6 mock tools for schema validity."""
        # 1. Business Registration
        bus_res, tc1 = check_business_registration(self.subject)
        self.assertTrue(tc1.startswith("TC-001-"))
        self.assertIsNotNone(bus_res.found)
        
        # 2. License Verification
        lic_res, tc2 = verify_professional_license(self.subject)
        self.assertTrue(tc2.startswith("TC-002-"))
        self.assertTrue(lic_res.found)
        self.assertEqual(lic_res.actualHolderName, "John Smith")
        
        # 3. Property Records
        prop_res, tc3 = lookup_property_records(self.subject)
        self.assertTrue(tc3.startswith("TC-003-"))
        self.assertEqual(prop_res.propertyType, "residential")
        
        # 4. Street View
        sv_res, tc4 = analyze_street_view(self.subject)
        self.assertTrue(tc4.startswith("TC-004-"))
        self.assertFalse(sv_res.businessSignageFound)
        
        # 5. Court Records
        court_res, tc5 = search_court_records(self.subject)
        self.assertTrue(tc5.startswith("TC-005-"))
        self.assertFalse(court_res.ofacMatch)
        
        # 6. Adverse Media
        adv_res, tc6 = scan_adverse_media(self.subject)
        self.assertTrue(tc6.startswith("TC-006-"))
        self.assertEqual(adv_res.bbbRating, "F")

    def test_cross_reference_scoring(self):
        """Test calculation of dimension and overall fraud scores."""
        # Setup specific mock results simulating basic shell company
        tool_results = {
            "businessRegistration": {
                "found": True,
                "registrationStatus": "active",
                "registeredAddress": "456 Corporate Blvd, Phoenix, AZ 85001"
            },
            "propertyRecords": {
                "propertyType": "residential",
                "neighboringBusinesses": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"] # > 10
            },
            "streetView": {
                "businessSignageFound": False,
                "matchesClaimedType": False,
                "googlePlacesListed": False
            },
            "licenseVerification": {
                "found": True,
                "licenseStatus": "expired",
                "nameMatch": False
            },
            "courtRecords": {
                "ofacMatch": False,
                "samExcluded": False,
                "fraudRelatedCases": 1,
                "bankruptcyFilings": ["BK1", "BK2"]
            },
            "adverseMedia": {
                "digitalFootprintScore": 0.2,
                "websiteSafeBrowsingStatus": "malicious",
                "bbbRating": "F"
            }
        }
        
        from backend.app.agent import run_cross_reference
        addr, ident, time_rel, flags, patterns = run_cross_reference(self.subject, tool_results)
        
        # Inconsistencies checks
        self.assertTrue(any(i.type == 'address_mismatch' for i in addr))
        self.assertTrue(any(i.type == 'property_type_mismatch' for i in addr))
        self.assertTrue(any(i.type == 'license_holder_mismatch' for i in ident))
        
        scores = calculate_dimension_scores(tool_results, addr, ident, time_rel)
        overall = calculate_overall_score(scores, patterns)
        
        # Verify scores are bounded
        self.assertTrue(0 <= scores.identityIntegrity <= 100)
        self.assertTrue(0 <= scores.addressLegitimacy <= 100)
        self.assertTrue(0 <= overall <= 100)

    def test_database_operations(self):
        """Test saving and loading reports from the fallback database."""
        report = run_investigation(self.subject)
        self.assertIsInstance(report, InvestigationReport)
        
        # Save report
        saved = save_investigation(report.model_dump())
        self.assertTrue(saved)
        
        # Retrieve report
        retrieved = get_investigation(report.investigationId)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["investigationId"], report.investigationId)
        
        # Clean up test database record
        fallback_path = get_fallback_path()
        if os.path.exists(fallback_path):
            with open(fallback_path, "r") as f:
                data = json.load(f)
            data = [r for r in data if r.get("investigationId") != report.investigationId]
            with open(fallback_path, "w") as f:
                json.dump(data, f)

if __name__ == '__main__':
    unittest.main()
