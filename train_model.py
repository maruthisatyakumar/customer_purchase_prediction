import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("cleaned_customer_data.csv")

print("Dataset Loaded Successfully")
print(df.head())

X = df[[
    'Age',
    'Income',
    'Pages_Visited',
    'Time_Spent_Minutes',
    'Cart_Activity'
]]

y = df['Purchase_Result']
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

joblib.dump(scaler, "scaler.pkl")

X_train, X_test, y_train, y_test = train_test_split(
    X_scaled,
    y,
    test_size=0.2,
    random_state=42
)

model = RandomForestClassifier(
    n_estimators=300,
    max_depth=15,
    min_samples_split=5,
    random_state=42
)

model.fit(X_train, y_train)
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

print("\nModel Accuracy:")
print(round(accuracy * 100, 2), "%")
joblib.dump(model, "purchase_model.pkl")
print("\nOptimized Model Saved Successfully!")