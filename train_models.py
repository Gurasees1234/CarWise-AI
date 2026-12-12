import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


# Load dataset
df = pd.read_csv("dataset/used_cars_dataset_v2.csv")

print("Original dataset:", df.shape)

# Convert asking price into numbers
df["AskPrice"] = pd.to_numeric(
    df["AskPrice"].astype(str).str.replace(r"[₹,\s]", "", regex=True),
    errors="coerce"
)

# Convert kilometres driven into numbers
df["kmDriven"] = pd.to_numeric(
    df["kmDriven"].astype(str).str.replace(r"[^\d.]", "", regex=True),
    errors="coerce"
)

# Remove duplicate records
df = df.drop_duplicates()

# Remove invalid manufacturing years
df = df[(df["Year"] >= 1990) & (df["Year"] <= 2024)]

# Calculate car age
df["CarAge"] = 2024 - df["Year"]

# Remove invalid prices
df = df[
    (df["AskPrice"] >= 20000) &
    (df["AskPrice"] <= 100000000)
]

# Remove invalid kilometre readings
df.loc[
    (df["kmDriven"] < 0) | (df["kmDriven"] > 1000000),
    "kmDriven"
] = None

# Remove records with missing important information
df = df.dropna(subset=[
    "Brand", "model", "Year", "AskPrice",
    "Transmission", "Owner", "FuelType"
])

# Select required columns
df = df[
    ["Brand", "model", "Year", "CarAge",
     "kmDriven", "Transmission", "Owner",
     "FuelType", "AskPrice"]
]

print("Cleaned dataset:", df.shape)
print("\nMissing values:")
print(df.isnull().sum())

print("\nFirst five records:")
print(df.head())



# Separate input features and target
X = df.drop("AskPrice", axis=1)
y = df["AskPrice"]

# Split dataset into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("\nTraining data:", X_train.shape)
print("Testing data:", X_test.shape)

# Fill missing kilometre values using training median
median_km = X_train["kmDriven"].median()

X_train["kmDriven"] = X_train["kmDriven"].fillna(median_km)
X_test["kmDriven"] = X_test["kmDriven"].fillna(median_km)

# Convert categorical columns into numerical columns
X_train = pd.get_dummies(X_train, dtype=int)
X_test = pd.get_dummies(X_test, dtype=int)

# Make sure training and testing have the same columns
X_test = X_test.reindex(columns=X_train.columns, fill_value=0)

print("\nTraining features after encoding:", X_train.shape)
print("Testing features after encoding:", X_test.shape)



# Create the models
models = {
    "Linear Regression": LinearRegression(),
    "Decision Tree": DecisionTreeRegressor(random_state=42),
    "Random Forest": RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )
}

results = {}

# Train and evaluate models
for name, model in models.items():

    print("\nTraining:", name)

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = mean_squared_error(y_test, predictions) ** 0.5
    r2 = r2_score(y_test, predictions)

    results[name] = {
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    }

    print("MAE:", round(mae, 2))
    print("RMSE:", round(rmse, 2))
    print("R2 Score:", round(r2, 4))


# Select the model with the highest R2 score
best_model_name = max(
    results,
    key=lambda name: results[name]["R2"]
)

best_model = models[best_model_name]

print("\nBest Model:", best_model_name)

# Save model and preprocessing information
joblib.dump({
    "model": best_model,
    "columns": X_train.columns.tolist(),
    "median_km": median_km
}, "models/carwise_random_forest_new.joblib")

print("\nModel saved successfully!")