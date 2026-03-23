import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.multioutput import MultiOutputClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from xgboost import XGBClassifier
from sklearn.ensemble import RandomForestClassifier

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet


# -------------------------
# LOAD DATASET
# -------------------------

data = pd.read_csv("synthetic_multidisease_dataset_13diseases.csv")

feature_cols = [
"age","sex","hemoglobin","wbc_count","platelet_count","glucose",
"cholesterol","bilirubin","alt_sgpt","ast_sgot","alkaline_phosphatase",
"creatinine","bun","vitamin_d","sodium","potassium","bmi",
"systolic_bp","diastolic_bp"
]

target_cols = [
"disease_heart","disease_liver","disease_diabetes","disease_anemia",
"disease_kidney","disease_thyroid","disease_hypertension",
"disease_hyperlipidemia","disease_obesity_risk","disease_infection",
"disease_vitamin_d_def","disease_electrolyte_imbalance",
"disease_metabolic_syndrome"
]

X = data[feature_cols]
y = data[target_cols]

# convert target to integer
y = y.astype(int)


# -------------------------
# TRAIN TEST SPLIT
# -------------------------

X_train, X_test, y_train, y_test = train_test_split(
X, y, test_size=0.2, random_state=42
)


# -------------------------
# MODELS
# -------------------------

xgb_model = MultiOutputClassifier(
XGBClassifier(
n_estimators=50,
max_depth=4,
learning_rate=0.1,
verbosity=0
)
)

rf_model = MultiOutputClassifier(
RandomForestClassifier(
n_estimators=50,
max_depth=6,
n_jobs=-1
)
)


# -------------------------
# TRAIN MODELS
# -------------------------

print("Training XGBoost...")
xgb_model.fit(X_train, y_train)

print("Training Random Forest...")
rf_model.fit(X_train, y_train)


# -------------------------
# PREDICTIONS
# -------------------------

xgb_pred = xgb_model.predict(X_test)
rf_pred = rf_model.predict(X_test)


# -------------------------
# ACCURACY
# -------------------------

xgb_accuracy = accuracy_score(
y_test.values.flatten(),
xgb_pred.flatten()
)

rf_accuracy = accuracy_score(
y_test.values.flatten(),
rf_pred.flatten()
)

print("XGBoost Accuracy:", xgb_accuracy)
print("Random Forest Accuracy:", rf_accuracy)


# -------------------------
# CLASSIFICATION REPORT
# -------------------------

xgb_report = classification_report(y_test, xgb_pred)
rf_report = classification_report(y_test, rf_pred)


# -------------------------
# CONFUSION MATRIX
# -------------------------

cm = confusion_matrix(
y_test.values.flatten(),
xgb_pred.flatten()
)

plt.figure(figsize=(6,5))

sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")

plt.title("Confusion Matrix")

plt.xlabel("Predicted")
plt.ylabel("Actual")

plt.savefig("confusion_matrix.png")

plt.close()


# -------------------------
# ACCURACY GRAPH
# -------------------------

plt.figure(figsize=(6,4))

plt.bar(["XGBoost","RandomForest"], [xgb_accuracy, rf_accuracy])

plt.title("Algorithm Accuracy Comparison")

plt.ylabel("Accuracy")

plt.savefig("accuracy_comparison.png")

plt.close()


# -------------------------
# FEATURE IMPORTANCE
# -------------------------

importance = xgb_model.estimators_[0].feature_importances_

fi_df = pd.DataFrame({
"feature":feature_cols,
"importance":importance
}).sort_values(by="importance",ascending=False)

plt.figure(figsize=(8,6))

sns.barplot(x="importance",y="feature",data=fi_df)

plt.title("Feature Importance")

plt.savefig("feature_importance.png")

plt.close()


# -------------------------
# GENERATE PDF REPORT
# -------------------------

styles = getSampleStyleSheet()

elements = []

elements.append(
Paragraph("Multi Disease Prediction Model Report", styles['Title'])
)

elements.append(Spacer(1,20))

elements.append(
Paragraph(f"XGBoost Accuracy: {xgb_accuracy}", styles['Normal'])
)

elements.append(
Paragraph(f"Random Forest Accuracy: {rf_accuracy}", styles['Normal'])
)

elements.append(Spacer(1,20))

elements.append(
Paragraph("XGBoost Classification Report:", styles['Heading2'])
)

elements.append(
Paragraph(xgb_report.replace("\n","<br/>"), styles['Normal'])
)

elements.append(Spacer(1,20))

elements.append(Image("accuracy_comparison.png", width=400, height=250))

elements.append(Spacer(1,20))

elements.append(Image("confusion_matrix.png", width=400, height=250))

elements.append(Spacer(1,20))

elements.append(Image("feature_importance.png", width=400, height=250))

pdf = SimpleDocTemplate("model_report.pdf")

pdf.build(elements)

print("Report generated: model_report.pdf")


# -------------------------
# PREDICTION FUNCTION
# -------------------------

def predict(sample, algorithm):

    if algorithm == "XGBoost":
        return xgb_model.predict(sample)

    else:
        return rf_model.predict(sample)