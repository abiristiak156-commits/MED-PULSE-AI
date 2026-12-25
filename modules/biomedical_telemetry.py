"""
Project: MED-PULSE-AI v3.0 (Advanced Biomedical DSP, NEWS2 Clinical AI & HL7 FHIR Telemedicine)
Modules 1-9: ECG HRV (SDNN/RMSSD), NEWS2 Sepsis/Shock Index, Edge-AI Triage, Dosage & HL7 FHIR
Lead Developer: Istiak Abir
Research Support, Ideation & Information Gathering: Nusrat Jahan Orin
Department of Information and Communication Engineering (ICE), BAUET
"""

import numpy as np
import json
import hashlib
import datetime

class BiomedicalDiagnosticEngine:
    def compute_ecg_hrv_metrics(self, rr_intervals_ms):
        """মডিউল ৭: Pan-Tompkins R-R ইন্টারভাল থেকে HRV (SDNN ও RMSSD) নির্ণয়"""
        rr = np.array(rr_intervals_ms, dtype=float)
        sdnn = round(float(np.std(rr)), 2)
        rmssd = round(float(np.sqrt(np.mean(np.diff(rr) ** 2))), 2)
        autonomic_status = "HIGH CARDIAC STRESS (LOW HRV)" if sdnn < 35.0 else "HEALTHY AUTONOMIC TONE"
        return {"SDNN_ms": sdnn, "RMSSD_ms": rmssd, "status": autonomic_status}

    def compute_news2_and_shock_index(self, hr_bpm, spo2_pct, sys_bp, resp_rate=18):
        """মডিউল ১ ও ৮: আন্তর্জাতিক NEWS2 Clinical Score ও Shock Index (HR/SBP) নির্ণয়"""
        shock_index = round(hr_bpm / max(sys_bp, 1), 2)
        news2 = 0
        if hr_bpm > 130 or hr_bpm < 40: news2 += 3
        elif hr_bpm > 110 or hr_bpm < 50: news2 += 2
        if spo2_pct <= 91: news2 += 3
        elif spo2_pct <= 93: news2 += 2
        if sys_bp <= 90 or sys_bp >= 220: news2 += 3
        elif sys_bp <= 100: news2 += 2
        if resp_rate >= 25 or resp_rate <= 8: news2 += 3

        risk_level = "CRITICAL SEPSIS / SHOCK RISK" if (news2 >= 7 or shock_index > 1.0) else (
            "MEDIUM CLINICAL RISK" if news2 >= 5 else "STABLE (LOW RISK)"
        )
        return {"NEWS2_Score": news2, "Shock_Index": shock_index, "clinical_verdict": risk_level}

    def edge_ai_imaging_triage(self, lesion_asymmetry_score, vascular_anomaly):
        """মডিউল ২: রেটিনা বা ত্বকের স্ক্যান ইমেজ থেকে প্রাথমিক রোগ নির্ণয়"""
        risk = round((lesion_asymmetry_score * 0.55) + (vascular_anomaly * 0.45), 2)
        return {
            "ai_risk_score": risk,
            "triage_priority": "URGENT SPECIALIST REFERRAL" if risk > 0.65 else "ROUTINE FOLLOW-UP"
        }

    def calculate_emergency_dosage(self, weight_kg, sys_bp):
        """মডিউল ৫: রোগীর ওজন ও রক্তচাপ অনুযায়ী জরুরি স্যালাইন ও ডোজ হিসাব"""
        iv_bolus_ml = round(weight_kg * 20.0, 1) if sys_bp < 95 else round(weight_kg * 5.0, 1)
        paracetamol_mg = min(round(weight_kg * 15.0), 1000)
        return {"iv_normal_saline_ml": iv_bolus_ml, "antipyretic_dose_mg": paracetamol_mg}

    def generate_hl7_fhir_bundle(self, patient_id, vitals_dict):
        """মডিউল ৯: আন্তর্জাতিক HL7 FHIR স্ট্যান্ডার্ডে ডিজিটাল মেডিকেল রিপোর্ট তৈরি"""
        bundle = {
            "resourceType": "DiagnosticReport",
            "id": patient_id,
            "status": "final",
            "issued": datetime.datetime.now().isoformat(),
            "facility": "Natore Rural Telemedicine Node -> Sadar Hospital ICU",
            "observations": vitals_dict
        }
        raw_str = json.dumps(bundle)
        bundle["integrity_sha256"] = hashlib.sha256(raw_str.encode()).hexdigest()[:20]
        return bundle

if __name__ == "__main__":
    bio = BiomedicalDiagnosticEngine()
    print("HRV:", bio.compute_ecg_hrv_metrics([810, 795, 820, 780, 805]))
    print("NEWS2:", bio.compute_news2_and_shock_index(132, 89, 86, 26))
    print("DOSAGE:", bio.calculate_emergency_dosage(62.0, 82))
    print("FHIR:", bio.generate_hl7_fhir_bundle("PAT-NATORE-09", {"HR": 132, "SpO2": 89}))
