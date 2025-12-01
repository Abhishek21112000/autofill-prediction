def simple_field_parse(text: str) -> dict:
    """
    Parse fields from text.
    """
    import re

    fields = {}
    debug = {"lines": [], "matches": {}}

    # Normalize
    norm = text.replace('\u2013', '-').replace('\u2014', '-').replace('\u2212', '-')
    
    raw_lines = [l for l in norm.splitlines() if l.strip()]
    lines = []
    for l in raw_lines:
        ln = re.sub(r'[\-–—]+', ':', l)
        ln = re.sub(r"[ \t]+", " ", ln).strip()
        lines.append(ln)

    debug['lines'] = lines.copy()

    def match_line(pattern, label):
        for ln in lines:
            m = re.search(pattern, ln, flags=re.IGNORECASE)
            if m:
                val = m.group(1).strip() if m.groups() else (ln.split(':', 1)[1].strip() if ':' in ln else ln.strip())
                debug['matches'][label] = {"line": ln, "value": val}
                return val, ln
        debug['matches'][label] = None
        return None, None

    # Email
    def normalize_email(raw: str) -> str:
        if not raw: return raw
        r = raw.strip().replace('(at)', '@').replace(' (at) ', '@').replace(' at ', '@')
        r = r.replace(' dot ', '.').replace(' dotcom', '.com').replace(' dot org', '.org')
        r = re.sub(r"\s*@\s*", "@", r)
        r = re.sub(r"\s*\.\s*", ".", r)
        return r.replace('(', '').replace(')', '')

    m = re.search(r"[\w\.-]+@[\w\.-]+", text)
    if m:
        fields['email'] = m.group(0)
        debug['matches']['email'] = {"line": None, "value": fields['email']}
    else:
        v, _ = match_line(r'(?:^|\s)(?:email|e?mail)[:\s]*(.*)', 'email')
        if v:
            norm_v = normalize_email(v)
            m2 = re.search(r"[\w\.-]+@[\w\.-]+", norm_v)
            fields['email'] = m2.group(0) if m2 else (norm_v if '@' in norm_v or 'example' in norm_v else None)

    # Date
    m = re.search(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b", text)
    if m:
        fields['date'] = m.group(1)
        debug['matches']['date'] = {"line": None, "value": fields['date']}
    else:
        v, _ = match_line(r'(?:^|\s)(?:date|data)[:\s]*(.*)', 'date')
        if v:
            m2 = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", v)
            if m2: fields['date'] = m2.group(1)

    # Name
    v, _ = match_line(r'(?:^|\s)[Nn]?ame[:\s]*(.*)', 'name')
    if v:
        fields['name'] = v.title()
    else:
        for ln in lines:
            words = ln.split()
            if 1 < len(words) <= 4 and re.match(r'^[A-Z][a-z]+$', words[0]):
                fields['name'] = ln.title()
                debug['matches']['name'] = {"line": ln, "value": fields['name']}
                break

    # Phone
    m = re.search(r"(\+?\d[\d\s\-()]{6,}\d)", text)
    if m:
        fields['phone'] = re.sub(r"[^+\d]", "", m.group(1))
        debug['matches']['phone'] = {"line": None, "value": fields['phone']}
    else:
        v, _ = match_line(r'(?:^|\s)(?:number|phone|tel)[:\s]*(.*)', 'phone')
        if v:
            fields['phone'] = re.sub(r"[^+\d]", "", v)

    prop = {}
    lease = {}

    # Address
    addr_val, _ = match_line(r'(?:^|\s)(?:address|premises)[:\s]*(.*)', 'address')
    if not addr_val:
        for l in lines:
            if re.search(r'\d{1,5}\s+[^,]+\b(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Lane|Ln|Dr|Drive)\b', l, flags=re.IGNORECASE):
                addr_val = l
                debug['matches']['address'] = {"line": l, "value": l}
                break
    if addr_val:
        prop['address_full'] = addr_val
        parts = [p.strip() for p in addr_val.split(',') if p.strip()]
        if len(parts) >= 3:
            last = parts[-1]
            z = re.search(r'(\d{5}(?:-\d{4})?)', last)
            if z:
                prop['zipcode'] = z.group(1)
                last = last.replace(z.group(1), '').strip().strip(',')
            st = re.search(r'\b([A-Z]{2})\b', last)
            if st: prop['state'] = st.group(1)
            prop['city'] = parts[-2]
        elif len(parts) == 2:
            last = parts[1]
            z = re.search(r'(\d{5}(?:-\d{4})?)', last)
            if z:
                prop['zipcode'] = z.group(1)
                last = last.replace(z.group(1), '').strip().strip(',')
            st = re.search(r'\b([A-Z]{2})\b', last)
            if st:
                prop['state'] = st.group(1)
                prop['city'] = re.sub(r'\b' + re.escape(st.group(1)) + r'\b', '', last).strip().strip(',')
            else:
                prop['city'] = last
        else:
            maddr = re.search(r"(.+?)\s+([A-Za-z\s]+)\s+([A-Z]{2})\s+(\d{5}(?:-\d{4})?)", addr_val)
            if maddr:
                prop['address_full'] = f"{maddr.group(1).strip()}, {maddr.group(2).strip()} {maddr.group(3)} {maddr.group(4)}"
                prop['city'] = maddr.group(2).strip()
                prop['state'] = maddr.group(3)
                prop['zipcode'] = maddr.group(4)
        
        # Unit
        u = re.search(r'\b((?:Apt|Apartment|Unit|Suite|Ste)\b\s*#?\s*[\w-]+)', addr_val, flags=re.IGNORECASE)
        if u: prop['unit'] = u.group(1)

    # Zip
    if 'zipcode' not in prop:
        z = re.search(r'\b(\d{5}(?:-\d{4})?)\b', text)
        if z: prop['zipcode'] = z.group(1)

    # Bed
    b = re.search(r'(\d+)\s*(?:b\s*e\s*d\s*s?|bedrooms|bedroom|beds|bed|br)\b', text, flags=re.IGNORECASE)
    if not b:
        for ln in lines:
            m = re.search(r'(?:^|\s)(?:beds|bedrooms|bed|br|beds?)[:\s\-]*(\d+)', ln, flags=re.IGNORECASE)
            if m:
                b = m
                break
    if b:
        try: prop['bedrooms'] = int(b.group(1))
        except: pass

    # Bath
    bath = re.search(r'(\d+(?:\.\d+)?)\s*(?:b\s*a\s*t\s*h\s*s?|bathrooms|bathroom|baths|bath|ba)\b', text, flags=re.IGNORECASE)
    if not bath:
        for ln in lines:
            m = re.search(r'(?:^|\s)(?:bath|baths|bathrooms|ba)[:\s\-]*(\d+(?:\.\d+)?)', ln, flags=re.IGNORECASE)
            if m:
                bath = m
                break
    if bath:
        try: prop['bathrooms'] = float(bath.group(1))
        except: pass

    # Sqft
    s = re.search(r'([\d,]{3,})\s*(?:sq\.? ?ft|sqft|square feet)', text, flags=re.IGNORECASE)
    if not s:
        for ln in lines:
            m = re.search(r'(?:^|\s)(?:sq\.?\s*ft|sqft|sqft:|square feet)[:\s\-]*([\d,]{2,})', ln, flags=re.IGNORECASE)
            if m:
                s = m
                break
    if s:
        try: prop['sqft'] = int(s.group(1).replace(',', ''))
        except: pass

    # Rent
    money = re.search(r'[$€£]\s?[\d,]+(?:\.\d{2})?', text)
    if money:
        lease['rent_amount'] = money.group(0)
        debug['matches']['rent_amount'] = {"line": None, "value": lease['rent_amount']}
    
    # Deposit
    sd, _ = match_line(r'(?:^|\s)(?:security deposit|deposit)[:\s]*(.*)', 'security_deposit')
    if sd: lease['security_deposit'] = sd

    # Due
    pd = re.search(r'due on the (\d{1,2})(?:st|nd|rd|th)?', text, flags=re.IGNORECASE)
    if pd: lease['payment_due_day'] = int(pd.group(1))

    # Pets
    if re.search(r'no pets|pets not allowed|pets prohibited', text, flags=re.IGNORECASE):
        lease['pets_allowed'] = False
    elif re.search(r'pets allowed|pets okay', text, flags=re.IGNORECASE):
        lease['pets_allowed'] = True

    # Smoking
    if re.search(r'no smoking|smoking prohibited', text, flags=re.IGNORECASE):
        lease['smoking_allowed'] = False
    elif re.search(r'smoking allowed|smoking permitted', text, flags=re.IGNORECASE):
        lease['smoking_allowed'] = True

    # Tenant
    if 'name' in fields: lease['tenant_name'] = fields.get('name')
    if 'email' in fields: lease['tenant_email'] = fields.get('email')
    if 'phone' in fields: lease['tenant_phone'] = fields.get('phone')

    # Dates
    sd_v, _ = match_line(r'(?:^|\s)(?:start date|commencement|lease start)[:\s]*(.*)', 'start_date')
    if sd_v: lease['start_date'] = sd_v
    ed_v, _ = match_line(r'(?:^|\s)(?:end date|termination|lease end)[:\s]*(.*)', 'end_date')
    if ed_v: lease['end_date'] = ed_v

    if 'date' in fields and 'start_date' not in lease:
        lease['start_date'] = fields.get('date')

    final_fields = {}
    if prop: final_fields['property'] = prop
    if lease: final_fields['lease'] = lease
    final_fields.update(fields)

    return {"fields": final_fields, "debug": debug}



def parse_real_estate_fields(text: str) -> dict:
    """
    Parse real estate fields from text.
    Returns a flat dictionary matching the user's requested schema.
    """
    import re
    
    # Initialize all fields with default values
    fields = {
        "basicInformation.name": "",
        "basicInformation.propertyType": "Office",
        "basicInformation.status": "active",
        "basicInformation.fund": "AriesView Fund I",
        "basicInformation.address": "",
        "basicInformation.city": "",
        "basicInformation.state": "",
        "basicInformation.zipcode": "",
        "propertyDetails.year_built": "",
        "propertyDetails.square_footage": "",
        "propertyDetails.psf": "",
        "propertyDetails.area_unit": "SF",
        "propertyDetails.units": "",
        "propertyDetails.landlord_name": "",
        "propertyDetails.landlord_address": "",
        "propertyFinancialsAndCharacteristics.analysis_start": "",
        "propertyFinancialsAndCharacteristics.analysis_period": 10,
        "propertyFinancialsAndCharacteristics.exit_valuation_noi": "",
        "propertyFinancialsAndCharacteristics.exit_cap_rate_growth": "",
        "propertyFinancialsAndCharacteristics.market_cap_rate": 0,
        "propertyFinancialsAndCharacteristics.discount_rate": 0,
        "acquisitionInformation.purchase_price_method": "Manual Input",
        "acquisitionInformation.upfront_capex": 0,
        "acquisitionInformation.due_diligence_costs": 0,
        "acquisitionInformation.selling_cost_at_exit": 0,
        "acquisitionInformation.purchase_price": 0,
        "assumptions.financing.interest_rate_fin_assumptions": 0,
        "assumptions.financing.years_interest_only": 0,
        "assumptions.financing.amortization_period": 30,
        "assumptions.financing.loan_term": 10,
        "assumptions.financing.loan_to_value": 0,
        "assumptions.financing.lender_fees": 0,
        "assumptions.operating.vacancy_rate": 0,
        "assumptions.operating.management_fee": 0,
    }

    try:
        import json
        # Clean up potential markdown code blocks or whitespace
        clean_text = text.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]
        
        data = json.loads(clean_text)
        if isinstance(data, dict):
            fields.update(data)
            return fields
    except Exception:
        pass


    # Helper to find value by regex
    def find_val(patterns, default=""):
        for p in patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                return m.group(1).strip()
        return default

    # --- Basic Information ---
    # Address
    addr_match = re.search(r'(?:Address|Location)[:\s]+(.*?)(?:\n|$)', text, re.IGNORECASE)
    if addr_match:
        full_addr = addr_match.group(1).strip()
        fields["basicInformation.address"] = full_addr
        # Try to parse City, State, Zip
        m_zip = re.search(r'\b(\d{5})\b', full_addr)
        if m_zip:
            fields["basicInformation.zipcode"] = m_zip.group(1)
            full_addr = full_addr.replace(m_zip.group(1), "")
        m_state = re.search(r'\b([A-Z]{2})\b', full_addr)
        if m_state:
            fields["basicInformation.state"] = m_state.group(1)
            # Assume city is before state
            parts = full_addr.split(m_state.group(1))
            before_state = parts[0].strip()
            if before_state.endswith(','):
                fields["basicInformation.city"] = before_state.rstrip(',')
            else:
                # Try to take the last part after a comma
                if ',' in before_state:
                    fields["basicInformation.city"] = before_state.split(',')[-1].strip()
                else:
                    # Fallback: take the last word(s)? Risky. Leave empty or try best guess.
                    pass
    
    # Name (Property Name)
    fields["basicInformation.name"] = find_val([r'(?:Property Name|Project Name)[:\s]+(.*?)(?:\n|$)'])

    # --- Property Details ---
    fields["propertyDetails.year_built"] = find_val([r'(?:Year Built|Built)[:\s]+(\d{4})'])
    
    sqft = find_val([r'(?:Square Footage|Sq\.? ?Ft\.?|NRA|RSF)[:\s]+([\d,]+)'])
    if sqft:
        fields["propertyDetails.square_footage"] = sqft.replace(',', '')
        
    units = find_val([r'(?:Units|No\. of Units)[:\s]+(\d+)'])
    if units:
        fields["propertyDetails.units"] = units

    # --- Financials ---
    pp = find_val([r'(?:Purchase Price|Price)[:\s]+[\$]?([\d,]+)'])
    if pp:
        fields["acquisitionInformation.purchase_price"] = int(pp.replace(',', ''))

    cap = find_val([r'(?:Cap Rate|Capitalization Rate)[:\s]+([\d\.]+)%?'])
    if cap:
        try:
            fields["propertyFinancialsAndCharacteristics.market_cap_rate"] = float(cap)
        except: pass

    # --- Cash Flows (Year 0 / T12 / Pro Forma) ---
    # This is complex. We'll try to find a table row for "Base Rent" and extract the first number found.
    # Then assign it to Year 0 as a placeholder.
    
    def extract_money_row(label):
        # Look for Label ... $123,456
        m = re.search(rf'{label}.*?[\$]?([\d,]+)', text, re.IGNORECASE)
        if m:
            return m.group(1).replace(',', '')
        return ""

    fields["cashFlows.year_0.baseRent"] = extract_money_row("Base Rent")
    fields["cashFlows.year_0.recoveryIncome"] = extract_money_row("Recovery")
    fields["cashFlows.year_0.vacancyAmount"] = extract_money_row("Vacancy")
    fields["cashFlows.year_0.taxes"] = extract_money_row("Tax")
    fields["cashFlows.year_0.insurance"] = extract_money_row("Insurance")
    
    # Populate T12 and Pro Forma with same values for demo purposes if not found separately
    for k in list(fields.keys()):
        if k.startswith("cashFlows.year_0"):
            suffix = k.split("cashFlows.year_0.")[1]
            val = fields[k]
            fields[f"cashFlows.t12.{suffix}"] = val
            fields[f"cashFlows.pro_forma_yr1.{suffix}"] = val

    # --- Initialize Growth Rates (15 years) ---
    # User requested specific keys for 15 years. We'll init them to empty strings.
    for i in range(1, 16):
        prefix = f"growthRates.year_{i}"
        fields[f"{prefix}.vacancyGrowthRate"] = ""
        fields[f"{prefix}.incomeGrowthRate"] = ""
        fields[f"{prefix}.opexGrowthExcludingTaxesRate"] = ""
        fields[f"{prefix}.propertyTaxGrowthRate"] = ""
        fields[f"{prefix}.capExGrowthRate"] = ""
        fields[f"{prefix}.propertyManagementFeeRate"] = ""
        fields[f"{prefix}.vacancyGrowth"] = ""
        
        
        t_prefix = f"tenantInfo.year_{i}"
        fields[f"{t_prefix}.rentAbatement"] = ""
        fields[f"{t_prefix}.otherAdjustments"] = ""
        fields[f"{t_prefix}.tenant_improvements"] = ""
        fields[f"{t_prefix}.leasing_commissions"] = ""
        fields[f"{t_prefix}.capital_reserves"] = ""
        fields[f"{t_prefix}.misc_capex"] = ""
        fields[f"{t_prefix}.misc_capEx"] = ""

    # Tenant Info Year 0, T12, Pro Forma
    for y in ["year_0", "t12", "pro_forma_yr1"]:
        t_prefix = f"tenantInfo.{y}"
        fields[f"{t_prefix}.rentAbatement"] = ""
        fields[f"{t_prefix}.otherAdjustments"] = ""
        fields[f"{t_prefix}.tenant_improvements"] = ""
        fields[f"{t_prefix}.leasing_commissions"] = ""
        fields[f"{t_prefix}.capital_reserves"] = ""
        fields[f"{t_prefix}.misc_capex"] = ""
        fields[f"{t_prefix}.misc_capEx"] = ""

    return fields
