import json
from docx import Document

def create_comprehensive_test_doc():
    """Generate a comprehensive test document with all Real Estate fields"""
    
    # Build complete data structure matching ALL frontend field IDs
    data = {
        # Basic Information
        "basicInformation.name": "Sunset Plaza Commercial Center",
        "basicInformation.propertyType": "Retail",
        "basicInformation.status": "Active",
        "basicInformation.fund": "AriesView Growth Fund II",
        "basicInformation.address": "1500 Commerce Boulevard",
        "basicInformation.city": "Austin",
        "basicInformation.state": "TX",
        "basicInformation.zipcode": "78701",

        # Property Details
        "propertyDetails.year_built": 2018,
        "propertyDetails.square_footage": 75000,
        "propertyDetails.psf": 285.50,
        "propertyDetails.area_unit": "SF",
        "propertyDetails.units": 12,
        "propertyDetails.landlord_name": "Sunset Properties LLC",
        "propertyDetails.landlord_address": "2200 Investment Drive, Dallas, TX 75201",

        # Financials & Characteristics
        "propertyFinancialsAndCharacteristics.analysis_start": "2025-01-15",
        "propertyFinancialsAndCharacteristics.analysis_period": 10,
        "propertyFinancialsAndCharacteristics.exit_valuation_noi": 1850000,
        "propertyFinancialsAndCharacteristics.exit_cap_rate_growth": 0.035,
        "propertyFinancialsAndCharacteristics.market_cap_rate": 0.065,
        "propertyFinancialsAndCharacteristics.discount_rate": 0.085,

        # Acquisition Information
        "acquisitionInformation.purchase_price_method": "Cap Rate Analysis",
        "acquisitionInformation.purchase_price": 21375000,
        "acquisitionInformation.upfront_capex": 750000,
        "acquisitionInformation.due_diligence_costs": 125000,
        "acquisitionInformation.selling_cost_at_exit": 0.025,

        # Assumptions - Financing
        "assumptions.financing.interest_rate_fin_assumptions": 0.058,
        "assumptions.financing.years_interest_only": 3,
        "assumptions.financing.amortization_period": 30,
        "assumptions.financing.loan_term": 10,
        "assumptions.financing.loan_to_value": 0.65,
        "assumptions.financing.lender_fees": 0.0075,
        
        # Assumptions - Operating
        "assumptions.operating.vacancy_rate": 0.08,
        "assumptions.operating.management_fee": 0.035
    }

    # Cash Flows - 3 columns (year_0, t12, pro_forma_yr1)
    cf_periods = ["year_0", "t12", "pro_forma_yr1"]
    cf_categories = [
        "baseRent", "recoveryIncome", "otherIncome", "rentAbatement",
        "vacancyAmount", "marketing", "administrative", "utilities",
        "payroll", "repairAndMaintenance", "mgmtOfEGR", "insurance", "taxes"
    ]
    
    for period in cf_periods:
        for category in cf_categories:
            # Generate realistic values
            if "Rent" in category or "Income" in category:
                value = 125000.0
            elif category in ["insurance", "taxes"]:
                value = 45000.0
            elif category in ["utilities", "payroll"]:
                value = 35000.0
            else:
                value = 15000.0
            data[f"cashFlows.{period}.{category}"] = value

    # Tenant Info - 18 columns (year_0, t12, pro_forma_yr1, year_1 through year_15)
    ti_periods = ["year_0", "t12", "pro_forma_yr1"] + [f"year_{i}" for i in range(1, 16)]
    ti_categories = [
        "rentAbatement", "otherAdjustments", "tenant_improvements",
        "leasing_commissions", "capital_reserves", "misc_capex"
    ]
    
    for period in ti_periods:
        for category in ti_categories:
            if "improvements" in category:
                value = 25000.0
            elif "commissions" in category:
                value = 18000.0
            elif "reserves" in category:
                value = 12000.0
            else:
                value = 5000.0
            data[f"tenantInfo.{period}.{category}"] = value

    # Growth Rates - 15 columns (year_1 through year_15)
    gr_periods = [f"year_{i}" for i in range(1, 16)]
    gr_categories = [
        "vacancyGrowthRate", "incomeGrowthRate", "opexGrowthExcludingTaxesRate",
        "propertyTaxGrowthRate", "capExGrowthRate", "propertyManagementFeeRate"
    ]
    
    for period in gr_periods:
        for category in gr_categories:
            # Vary rates slightly for realism
            if "income" in category.lower():
                value = 0.028
            elif "tax" in category.lower():
                value = 0.032
            else:
                value = 0.025
            data[f"growthRates.{period}.{category}"] = value

    # Create DOCX file with JSON content
    doc = Document()
    doc.add_paragraph(json.dumps(data, indent=2))
    
    output_file = "test_real_estate_full.docx"
    doc.save(output_file)
    
    print(f"✓ Created {output_file}")
    print(f"✓ Total fields: {len(data)}")
    print(f"\nYou can now upload this file at: http://127.0.0.1:8000/real-estate")

if __name__ == "__main__":
    create_comprehensive_test_doc()
