
import streamlit as st
import pandas as pd
from fpdf import FPDF
import tempfile


st.set_page_config(page_title="Multi-Disease Risk & Model Reports", layout="wide")
st.title("Multi-Disease Risk & Model Performance Reports")

# ------------------------
# Patient Info
# ------------------------
patient_name = st.text_input("Patient Name", "John Doe", key="patient_name_input")
age = st.number_input("Age", min_value=0, max_value=120, step=1, value=45, key="age_input")
sex = st.selectbox("Sex", ["Male", "Female", "Other"], index=0, key="sex_input")

st.markdown("### Enter Lab Test Values")

# ------------------------
# Patient Lab Inputs with unique keys
# ------------------------
hemoglobin = st.number_input("Hemoglobin (g/dL)", 0.0, 20.0, 14.0, 0.1, key="hemoglobin_input")
wbc_count = st.number_input("WBC Count (/µL)", 0, 20000, 7000, 1, key="wbc_input")
platelet_count = st.number_input("Platelet Count (/µL)", 0, 1000000, 250000, 1000, key="platelet_input")
glucose = st.number_input("Glucose (mg/dL)", 0.0, 500.0, 110.0, 0.1, key="glucose_input")
cholesterol = st.number_input("Cholesterol (mg/dL)", 0.0, 500.0, 210.0, 0.1, key="cholesterol_input")
bilirubin = st.number_input("Bilirubin (mg/dL)", 0.0, 10.0, 1.0, 0.1, key="bilirubin_input")
alt_sgpt = st.number_input("ALT (SGPT) U/L", 0.0, 500.0, 45.0, 0.1, key="alt_input")
ast_sgot = st.number_input("AST (SGOT) U/L", 0.0, 500.0, 35.0, 0.1, key="ast_input")
alkaline_phosphatase = st.number_input("Alkaline Phosphatase U/L", 0.0, 500.0, 100.0, 0.1, key="alkaline_input")
creatinine = st.number_input("Creatinine (mg/dL)", 0.0, 10.0, 1.0, 0.01, key="creatinine_input")
bun = st.number_input("BUN (mg/dL)", 0.0, 100.0, 15.0, 0.1, key="bun_input")
vitamin_d = st.number_input("Vitamin D (ng/mL)", 0.0, 100.0, 18.0, 0.1, key="vitd_input")
sodium = st.number_input("Sodium (mmol/L)", 0.0, 200.0, 140.0, 0.1, key="sodium_input")
potassium = st.number_input("Potassium (mmol/L)", 0.0, 10.0, 4.2, 0.1, key="potassium_input")
bmi = st.number_input("BMI", 0.0, 50.0, 27.0, 0.1, key="bmi_input")
systolic_bp = st.number_input("Systolic BP (mmHg)", 0, 250, 135, 1, key="systolic_input")
diastolic_bp = st.number_input("Diastolic BP (mmHg)", 0, 200, 85, 1, key="diastolic_input")
tsh = st.number_input("TSH (mIU/L)", 0.0, 20.0, 5.2, 0.01, key="tsh_input")

# ------------------------
# Standard Ranges
# ------------------------
standard_ranges = {
    "Hemoglobin (g/dL)": (12, 16),
    "WBC Count (/µL)": (4000, 11000),
    "Platelet Count (/µL)": (150000, 450000),
    "Glucose (mg/dL)": (70, 140),
    "Cholesterol (mg/dL)": (0, 200),
    "Bilirubin (mg/dL)": (0.1, 1.2),
    "ALT (SGPT) U/L": (0, 56),
    "AST (SGOT) U/L": (0, 40),
    "Alkaline Phosphatase U/L": (44, 147),
    "Creatinine (mg/dL)": (0.6, 1.2),
    "BUN (mg/dL)": (7, 20),
    "Vitamin D (ng/mL)": (20, 50),
    "Sodium (mmol/L)": (135, 145),
    "Potassium (mmol/L)": (3.5, 5.0),
    "BMI": (18.5, 24.9),
    "Systolic BP (mmHg)": (90, 120),
    "Diastolic BP (mmHg)": (60, 80),
    "TSH (mIU/L)": (0.4, 4.0)
}

patient_values = {
    "Hemoglobin (g/dL)": hemoglobin,
    "WBC Count (/µL)": wbc_count,
    "Platelet Count (/µL)": platelet_count,
    "Glucose (mg/dL)": glucose,
    "Cholesterol (mg/dL)": cholesterol,
    "Bilirubin (mg/dL)": bilirubin,
    "ALT (SGPT) U/L": alt_sgpt,
    "AST (SGOT) U/L": ast_sgot,
    "Alkaline Phosphatase U/L": alkaline_phosphatase,
    "Creatinine (mg/dL)": creatinine,
    "BUN (mg/dL)": bun,
    "Vitamin D (ng/mL)": vitamin_d,
    "Sodium (mmol/L)": sodium,
    "Potassium (mmol/L)": potassium,
    "BMI": bmi,
    "Systolic BP (mmHg)": systolic_bp,
    "Diastolic BP (mmHg)": diastolic_bp,
    "TSH (mIU/L)": tsh
}

# ------------------------
# Lab Matrix Table with Risk %
# ------------------------
matrix_data = []
for key, val in patient_values.items():
    low, high = standard_ranges[key]
    if val < low:
        status = "Low"
        risk = round((low - val)/low * 100,2)
    elif val > high:
        status = "High"
        risk = round((val - high)/high * 100,2)
    else:
        status = "Normal"
        risk = 0.0
    matrix_data.append([key, val, f"{low}-{high}", status, risk])

matrix_df = pd.DataFrame(matrix_data, columns=["Parameter", "Patient Value", "Standard Range", "Status", "Risk (%)"])

# ------------------------
# Disease Risk Table
# ------------------------
diseases = [
    "Heart Disease","Liver Disease","Diabetes","Anemia","Kidney Disease",
    "Thyroid Disorder","Hypertension","Hyperlipidemia","Obesity Risk",
    "Infection","Vitamin D Deficiency","Electrolyte Imbalance","Metabolic Syndrome"
]

risk_percent = [
    (cholesterol-200)/200*100 if cholesterol>200 else 1.5,
    (alt_sgpt-56)/56*100 if alt_sgpt>56 else 3.5,
    (glucose-140)/140*100 if glucose>140 else 1.5,
    (12-hemoglobin)/12*100 if hemoglobin<12 else 2.0,
    (creatinine-1.2)/1.2*100 if creatinine>1.2 else 0.5,
    (tsh-4.0)/4.0*100 if tsh>4.0 else 0.5,
    (systolic_bp-120)/120*100 if systolic_bp>120 else 78.0,
    (cholesterol-130)/130*100 if cholesterol>130 else 0.0,
    (bmi-24.9)/24.9*100 if bmi>24.9 else 1.5,
    0.5,
    (20-vitamin_d)/20*100 if vitamin_d<20 else 0.5,
    ((135-sodium)/135*50 + (3.5-potassium)/3.5*50) if (sodium<135 or potassium<3.5) else 0.0,
    0.0
]

risk_level = []
for r in risk_percent:
    if r >= 50: risk_level.append("High Risk")
    elif r >= 10: risk_level.append("Moderate Risk")
    elif r > 0: risk_level.append("Low Risk")
    else: risk_level.append("No Risk")

risk_df = pd.DataFrame({
    "Disease": diseases,
    "Risk (%)": [round(r,2) for r in risk_percent],
    "Risk Level": risk_level
})

# ------------------------
# Display Patient Tables
# ------------------------
if patient_name:
    st.subheader(f"Disease Risk Table for {patient_name}")
    st.dataframe(risk_df)
    st.subheader(f"Lab Value Matrix for {patient_name}")
    st.dataframe(matrix_df)
    overall_risk = round(sum(risk_percent)/len(risk_percent),2)
    st.markdown(f"**Overall Health Risk Score:** {overall_risk}%")

    # ------------------------
    # PDF Download for Patient
    # ------------------------
    def create_pdf(risk_df, matrix_df, patient_name, sex, overall_risk):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial","B",16)
        pdf.cell(0,10,"Multi-Disease Risk & Lab Matrices Report",ln=True,align="C")
        pdf.ln(5)
        pdf.set_font("Arial","",12)
        pdf.cell(0,10,f"Patient Name: {patient_name}",ln=True)
        pdf.cell(0,10,f"Sex: {sex}",ln=True)
        pdf.cell(0,10,f"Overall Health Risk Score: {overall_risk}%",ln=True)
        pdf.ln(5)

        # Disease Risk Table
        pdf.set_font("Arial","B",12)
        pdf.cell(80,10,"Disease",1)
        pdf.cell(40,10,"Risk (%)",1)
        pdf.cell(60,10,"Risk Level",1)
        pdf.ln()
        pdf.set_font("Arial","",12)
        for i,row in risk_df.iterrows():
            pdf.cell(80,10,str(row["Disease"]),1)
            pdf.cell(40,10,str(row["Risk (%)"]),1)
            pdf.cell(60,10,str(row["Risk Level"]),1)
            pdf.ln()
        pdf.ln(5)

        # Lab Matrix Table
        pdf.set_font("Arial","B",12)
        pdf.cell(60,10,"Parameter",1)
        pdf.cell(40,10,"Patient Value",1)
        pdf.cell(50,10,"Standard Range",1)
        pdf.cell(30,10,"Status",1)
        pdf.cell(20,10,"Risk (%)",1)
        pdf.ln()
        pdf.set_font("Arial","",12)
        for i,row in matrix_df.iterrows():
            pdf.cell(60,10,str(row["Parameter"]),1)
            pdf.cell(40,10,str(row["Patient Value"]),1)
            pdf.cell(50,10,str(row["Standard Range"]),1)
            pdf.cell(30,10,str(row["Status"]),1)
            pdf.cell(20,10,str(row["Risk (%)"]),1)
            pdf.ln()
        return pdf

    pdf = create_pdf(risk_df, matrix_df, patient_name, sex, overall_risk)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        pdf.output(tmp_file.name)
        tmp_file_path = tmp_file.name

    st.download_button(
        "Download Full Patient Report (PDF)",
        data=open(tmp_file_path,"rb").read(),
        file_name=f"{patient_name}_full_report.pdf",
        mime="application/pdf"
    )

# ------------------------
# Model Report Section
# ------------------------
st.markdown("---")
st.subheader("Model Performance Report")

# Example metrics (replace with your real model data)
model_metrics = {
    "Disease": ["Heart Disease","Diabetes","Hypertension","Obesity Risk"],
    "Model 1 Accuracy (%)": [95.0, 92.0, 90.0, 88.0],
    "Model 2 Accuracy (%)": [94.0, 91.5, 91.0, 89.0]
}

model_df = pd.DataFrame(model_metrics)
st.dataframe(model_df)

def create_model_pdf(df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial","B",16)
    pdf.cell(0,10,"Model Performance Report",ln=True,align="C")
    pdf.ln(10)
    pdf.set_font("Arial","B",12)
    pdf.cell(60,10,"Disease",1)
    pdf.cell(60,10,"Model 1 Accuracy (%)",1)
    pdf.cell(60,10,"Model 2 Accuracy (%)",1)
    pdf.ln()
    pdf.set_font("Arial","",12)
    for i,row in df.iterrows():
        pdf.cell(60,10,str(row["Disease"]),1)
        pdf.cell(60,10,str(row["Model 1 Accuracy (%)"]),1)
        pdf.cell(60,10,str(row["Model 2 Accuracy (%)"]),1)
        pdf.ln()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        pdf.output(tmp_file.name)
        return tmp_file.name

model_pdf_path = create_model_pdf(model_df)

st.download_button(
    "Download Model Performance Report",
    data=open(model_pdf_path,"rb").read(),
    file_name="model_performance_report.pdf",
    mime="application/pdf"
) 
