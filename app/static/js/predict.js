(() => {
  const form = document.getElementById('predictForm');
  if (!form) return;

  const submitButton = document.getElementById('predictBtn');
  const buttonText = submitButton?.querySelector('.btn-text');
  const spinner = submitButton?.querySelector('.spinner-border');
  const overlay = document.getElementById('predictionOverlay');
  const summary = document.getElementById('validationSummary');
  const creditError = document.getElementById('creditHistoryError');
  const loadSampleBtn = document.getElementById('loadSampleBtn');
  const rateSelect = document.getElementById('InterestRateSelect');
  const rateHidden = document.getElementById('InterestRateHidden');

  const fields = {
    ApplicantName: document.getElementById('ApplicantName'),
    EmailAddress: document.getElementById('EmailAddress'),
    PhoneNumber: document.getElementById('PhoneNumber'),
    Age: document.getElementById('Age'),
    Gender: document.getElementById('Gender'),
    Married: document.getElementById('Married'),
    ApplicantIncome: document.getElementById('ApplicantIncome'),
    CoapplicantIncome: document.getElementById('CoapplicantIncome'),
    LoanAmount: document.getElementById('LoanAmount'),
    Loan_Amount_Term: document.getElementById('Loan_Amount_Term'),
    ActiveLoans: document.getElementById('ActiveLoans'),
    PendingLoanApplications: document.getElementById('PendingLoanApplications'),
    Education: document.getElementById('Education'),
    Self_Employed: document.getElementById('Self_Employed'),
    Dependents: document.getElementById('Dependents'),
    Property_Area: document.getElementById('Property_Area'),
    confirmationCheck: document.getElementById('confirmationCheck'),
  };

  const creditRadios = Array.from(form.querySelectorAll('input[name="Credit_History"]'));

  // Live EMI calculator preview elements
  const prevTotalIncome = document.getElementById('prevTotalIncome');
  const prevLoanPrincipal = document.getElementById('prevLoanPrincipal');
  const prevRate = document.getElementById('prevRate');
  const prevLti = document.getElementById('prevLti');
  const prevEmi = document.getElementById('prevEmi');
  const prevEmiPct = document.getElementById('prevEmiPct');

  const parseNumber = (raw) => {
    const cleaned = String(raw || '').replace(/[₹,\s]/g, '').replace(/^(rs\.?|inr)/i, '');
    if (!cleaned) return NaN;
    return Number(cleaned);
  };

  const formatIndianDigits = (digits) => {
    if (!digits) return '';
    const clean = digits.replace(/^0+(?=\d)/, '');
    if (clean.length <= 3) return clean;
    const lastThree = clean.slice(-3);
    const rest = clean.slice(0, -3).replace(/\B(?=(\d{2})+(?!\d))/g, ',');
    return `${rest},${lastThree}`;
  };

  const fmtINR = (n) => (Number.isFinite(n)
    ? `₹${Math.round(n).toLocaleString('en-IN')}`
    : '—');

  const attachINRFormatting = (el) => {
    if (!el) return;
    el.addEventListener('input', () => {
      const digitsOnly = el.value.replace(/\D/g, '');
      el.value = formatIndianDigits(digitsOnly);
      updatePreview();
    });
  };

  const updatePreview = () => {
    const appInc = parseNumber(fields.ApplicantIncome?.value);
    const coInc = parseNumber(fields.CoapplicantIncome?.value || '0');
    const principal = parseNumber(fields.LoanAmount?.value);
    const term = parseFloat(fields.Loan_Amount_Term?.value || '');
    const annualRate = parseFloat(rateSelect?.value || '9.5');

    if (rateHidden && Number.isFinite(annualRate)) {
      rateHidden.value = annualRate;
    }
    if (prevRate && Number.isFinite(annualRate)) {
      prevRate.textContent = `${annualRate.toFixed(1)}% p.a.`;
    }

    const totalInc = (Number.isFinite(appInc) ? appInc : 0) + (Number.isFinite(coInc) ? coInc : 0);

    if (prevTotalIncome) prevTotalIncome.textContent = totalInc > 0 ? fmtINR(totalInc) : '—';
    if (prevLoanPrincipal) prevLoanPrincipal.textContent = Number.isFinite(principal) && principal > 0 ? fmtINR(principal) : '—';

    if (prevLti) {
      prevLti.textContent = (Number.isFinite(principal) && principal > 0 && totalInc > 0)
        ? `${(principal / (totalInc * 12)).toFixed(2)}x`
        : '—';
    }

    if (Number.isFinite(principal) && principal > 0 && Number.isFinite(term) && term > 0 && Number.isFinite(annualRate)) {
      const r = (annualRate / 100) / 12;
      let emi;
      if (r > 0) {
        const factor = Math.pow(1 + r, term);
        emi = (principal * r * factor) / (factor - 1);
      } else {
        emi = principal / term;
      }
      if (prevEmi) prevEmi.textContent = fmtINR(emi);
      if (prevEmiPct) {
        if (totalInc > 0) {
          const pct = (emi / totalInc) * 100;
          prevEmiPct.textContent = `${pct.toFixed(1)}%`;
          prevEmiPct.className = `mono ${pct > 50 ? 'text-danger' : (pct > 35 ? 'text-warning' : 'text-success')}`;
        } else {
          prevEmiPct.textContent = '—';
          prevEmiPct.className = 'mono';
        }
      }
    } else {
      if (prevEmi) prevEmi.textContent = '—';
      if (prevEmiPct) {
        prevEmiPct.textContent = '—';
        prevEmiPct.className = 'mono';
      }
    }
  };

  const setValidity = (el, ok, msg) => {
    if (!el) return true;
    el.classList.toggle('is-invalid', !ok);
    el.classList.toggle('is-valid', ok && String(el.value).trim() !== '');
    const fb = el.parentElement?.querySelector('.invalid-feedback');
    if (fb && msg && !ok) fb.textContent = msg;
    return ok;
  };

  const validateOptionalEmail = () => {
    const val = (fields.EmailAddress?.value || '').trim();
    if (!val) {
      fields.EmailAddress?.classList.remove('is-invalid', 'is-valid');
      return true;
    }
    return setValidity(fields.EmailAddress, /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val), 'Enter a valid email address.');
  };

  const validateOptionalPhone = () => {
    const val = (fields.PhoneNumber?.value || '').trim();
    if (!val) {
      fields.PhoneNumber?.classList.remove('is-invalid', 'is-valid');
      return true;
    }
    return setValidity(fields.PhoneNumber, /^\d{10}$/.test(val), 'Enter a valid 10-digit phone number.');
  };

  const validateOptionalAge = () => {
    const val = (fields.Age?.value || '').trim();
    if (!val) {
      fields.Age?.classList.remove('is-invalid', 'is-valid');
      return true;
    }
    const n = Number(val);
    return setValidity(fields.Age, Number.isInteger(n) && n >= 18 && n <= 80, 'Age must be between 18 and 80.');
  };

  const validateINRNumber = (el, min, strict, msg) => {
    const n = parseNumber(el?.value);
    const ok = Number.isFinite(n) && (strict ? n > min : n >= min);
    return setValidity(el, ok, msg);
  };

  const validateWholeCount = (el, label) => {
    const val = String(el?.value ?? '').trim();
    if (val === '') return setValidity(el, true);
    const n = Number(val);
    const ok = /^\d+$/.test(val) && Number.isInteger(n) && n >= 0 && n <= 50;
    return setValidity(el, ok, `${label} must be a whole number (0–50).`);
  };

  const validateRequiredSelect = (el, msg) => setValidity(el, Boolean((el?.value || '').trim()), msg);

  const validateCredit = () => {
    const ok = creditRadios.some((r) => r.checked);
    creditError?.classList.toggle('d-none', ok);
    return ok;
  };

  const clearLoading = () => {
    if (submitButton) submitButton.disabled = false;
    spinner?.classList.add('d-none');
    if (buttonText) buttonText.innerHTML = '<i class="fa-solid fa-shield-halved"></i> Run Risk Assessment';
    overlay?.classList.add('d-none');
  };

  const setLoading = () => {
    if (submitButton) submitButton.disabled = true;
    spinner?.classList.remove('d-none');
    if (buttonText) buttonText.textContent = 'Preparing…';
    overlay?.classList.remove('d-none');
  };

  // Fill realistic example values (in Indian Rupees)
  loadSampleBtn?.addEventListener('click', () => {
    fields.ApplicantName.value = 'Rahul Sharma';
    fields.EmailAddress.value = '';
    fields.PhoneNumber.value = '';
    fields.Age.value = '32';
    fields.Gender.value = 'Male';
    fields.Married.value = 'Yes';
    fields.Dependents.value = '1';
    fields.Education.value = 'Graduate';
    fields.Self_Employed.value = 'No';
    fields.Property_Area.value = 'Semiurban';
    fields.ApplicantIncome.value = formatIndianDigits('5800');
    fields.CoapplicantIncome.value = formatIndianDigits('1900');
    fields.LoanAmount.value = formatIndianDigits('145000');
    fields.Loan_Amount_Term.value = '360';
    if (fields.ActiveLoans) fields.ActiveLoans.value = '1';
    if (fields.PendingLoanApplications) fields.PendingLoanApplications.value = '0';
    const goodRadio = document.getElementById('CreditGood');
    if (goodRadio) goodRadio.checked = true;
    if (fields.confirmationCheck) fields.confirmationCheck.checked = true;
    creditError?.classList.add('d-none');
    summary?.classList.add('d-none');
    form.querySelectorAll('.is-invalid').forEach((el) => el.classList.remove('is-invalid'));
    updatePreview();
  });

  attachINRFormatting(fields.ApplicantIncome);
  attachINRFormatting(fields.CoapplicantIncome);
  attachINRFormatting(fields.LoanAmount);

  ['input', 'change'].forEach((evt) => {
    fields.Loan_Amount_Term?.addEventListener(evt, updatePreview);
    rateSelect?.addEventListener(evt, updatePreview);
  });

  creditRadios.forEach((r) => r.addEventListener('change', validateCredit));

  form.addEventListener('submit', (event) => {
    const errors = [];
    if (!validateOptionalEmail()) errors.push('Valid email address');
    if (!validateOptionalPhone()) errors.push('10-digit phone number');
    if (!validateOptionalAge()) errors.push('Age between 18 and 80');
    if (!validateRequiredSelect(fields.Gender, 'Select gender.')) errors.push('Gender');
    if (!validateRequiredSelect(fields.Married, 'Select marital status.')) errors.push('Marital Status');
    if (!validateRequiredSelect(fields.Dependents, 'Select dependents.')) errors.push('Dependents');
    if (!validateRequiredSelect(fields.Education, 'Select education.')) errors.push('Education');
    if (!validateRequiredSelect(fields.Self_Employed, 'Select employment status.')) errors.push('Self Employed');
    if (!validateRequiredSelect(fields.Property_Area, 'Select property area.')) errors.push('Property Area');
    if (!validateINRNumber(fields.ApplicantIncome, 0, true, 'Applicant income must be greater than ₹0.')) errors.push('Applicant Income');
    if (!validateINRNumber(fields.CoapplicantIncome, 0, false, 'Co-applicant income must be ₹0 or greater.')) errors.push('Co-applicant Income');
    if (!validateINRNumber(fields.LoanAmount, 1000, false, 'Enter a loan amount of at least ₹1,000.')) errors.push('Loan Amount');
    if (!validateRequiredSelect(fields.Loan_Amount_Term, 'Select repayment term.')) errors.push('Repayment Term');
    if (!validateWholeCount(fields.ActiveLoans, 'Active loans')) errors.push('Active Loans');
    if (!validateWholeCount(fields.PendingLoanApplications, 'Pending loan applications')) errors.push('Pending Loan Applications');
    if (!validateCredit()) errors.push('Credit History');

    if (fields.confirmationCheck && !fields.confirmationCheck.checked) {
      fields.confirmationCheck.classList.add('is-invalid');
      errors.push('Confirmation checkbox');
    } else {
      fields.confirmationCheck?.classList.remove('is-invalid');
    }

    if (errors.length > 0) {
      event.preventDefault();
      if (summary) {
        summary.innerHTML = `<strong>Please complete or correct:</strong> ${errors.join(', ')}.`;
        summary.classList.remove('d-none');
      }
      form.querySelector('.is-invalid')?.focus();
      return;
    }

    // Ensure clean numeric hidden rate before submission
    if (rateHidden && rateSelect) {
      rateHidden.value = rateSelect.value;
    }
    summary?.classList.add('d-none');
    setLoading();
  });

  form.addEventListener('reset', () => {
    window.setTimeout(() => {
      summary?.classList.add('d-none');
      creditError?.classList.add('d-none');
      form.querySelectorAll('.is-valid, .is-invalid').forEach((el) => el.classList.remove('is-valid', 'is-invalid'));
      if (rateSelect && rateHidden) {
        rateSelect.selectedIndex = Array.from(rateSelect.options).findIndex((o) => o.defaultSelected);
        if (rateSelect.selectedIndex < 0) rateSelect.selectedIndex = 0;
        rateHidden.value = rateSelect.value;
      }
      clearLoading();
      updatePreview();
    }, 0);
  });

  window.addEventListener('pageshow', clearLoading);

  if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => new bootstrap.Tooltip(el));
  }

  updatePreview();
})();
