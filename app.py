import streamlit as st
import pandas as pd
from pathlib import Path
from PIL import Image

import ui
from src.damage_detection.detect_damage import detect_damage

try:
    from src.price_prediction.predict_price import predict_car_price
    PRICE_MODEL_AVAILABLE = True
except ImportError as error:
    PRICE_MODEL_AVAILABLE = False
    print("Price model error:", error)


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset" / "used_cars_dataset_v2.csv"

DAMAGE_REPAIR_ESTIMATES = {
    "dent": 8000,
    "scratch": 3000,
    "crack": 7000,
    "broken_lamp": 5000,
    "shattered_glass": 12000,
    "flat_tire": 4000
}
DEFAULT_DAMAGE_REPAIR_ESTIMATE = 5000

CONDITION_ADJUSTMENTS = {
    "Engine": {"Good": 0.00, "Average": 0.03, "Poor": 0.08},
    "Transmission": {"Good": 0.00, "Average": 0.02, "Poor": 0.05},
    "Brakes": {"Good": 0.00, "Average": 0.01, "Poor": 0.02},
    "Tyres": {"Good": 0.00, "Average": 0.01, "Poor": 0.02}
}


@st.cache_data
def load_car_data():
    data = pd.read_csv(DATASET_PATH)
    brands = sorted(data["Brand"].dropna().astype(str).unique())
    fuel_types = sorted(data["FuelType"].dropna().astype(str).unique())
    transmissions = sorted(data["Transmission"].dropna().astype(str).unique())
    owners = sorted(data["Owner"].dropna().astype(str).unique())
    return data, brands, fuel_types, transmissions, owners


def estimate_exterior_repair_cost(damage_counts):
    total = 0
    for damage_type, count in damage_counts.items():
        damage_key = str(damage_type).lower().replace(" ", "_")
        rate = DAMAGE_REPAIR_ESTIMATES.get(
            damage_key, DEFAULT_DAMAGE_REPAIR_ESTIMATE
        )
        total += rate * int(count)
    return total


def calculate_mechanical_deduction(base_price, ratings):
    breakdown = {}
    for component, condition in ratings.items():
        percentage = CONDITION_ADJUSTMENTS[component][condition]
        deduction = base_price * percentage
        breakdown[component] = {
            "condition": condition,
            "percentage": percentage * 100,
            "deduction": deduction
        }

    total = sum(item["deduction"] for item in breakdown.values())
    return total, breakdown


def combine_damage_counts(results):
    combined_counts = {}
    for result in results:
        for damage, count in result["damage_counts"].items():
            combined_counts[damage] = combined_counts.get(damage, 0) + count
    return combined_counts


def initialize_session():
    defaults = {
        "workflow_step": 1,
        "damage_results": [],
        "base_price": None,
        "car_details": None,
        "damage_analysis_done": False,
        "exterior_repair_cost_input": 0.0,
        "condition_ratings": {},
        "scroll_to_top": False
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def handle_vehicle_details(car_details):
    try:
        with ui.spinner("Estimating the base vehicle price..."):
            base_price = predict_car_price(car_details)

        st.session_state.car_details = car_details
        st.session_state.base_price = base_price
        st.session_state.damage_results = []
        st.session_state.damage_analysis_done = False
        st.session_state.exterior_repair_cost_input = 0.0
        st.session_state.condition_ratings = {}
        st.session_state.workflow_step = 2
        st.session_state.scroll_to_top = True
        st.rerun()
    except Exception as error:
        ui.show_error(f"Price prediction error: {error}")


def analyze_uploaded_images(uploaded_images):
    all_results = []

    for uploaded_file in uploaded_images:
        try:
            image = Image.open(uploaded_file).convert("RGB")
            result = detect_damage(image)

            all_results.append({
                "filename": uploaded_file.name,
                "original_image": image,
                "annotated_image": result["annotated_image"],
                "detections": result["detections"],
                "damage_counts": result["damage_counts"],
                "total_damages": result["total_damages"]
            })
        except Exception as error:
            ui.show_error(f"Could not process {uploaded_file.name}: {error}")

    st.session_state.damage_results = all_results
    st.session_state.damage_analysis_done = bool(all_results)

    damage_counts = combine_damage_counts(all_results)
    st.session_state.exterior_repair_cost_input = estimate_exterior_repair_cost(
        damage_counts
    )

    if all_results:
        ui.show_success("Exterior inspection completed!")


def go_to_step(step):
    st.session_state.workflow_step = step
    st.session_state.scroll_to_top = True
    st.rerun()


def main():
    ui.setup_page()
    initialize_session()

    try:
        car_data, brands, fuel_types, transmissions, owners = load_car_data()
        data_options_available = True
    except Exception as error:
        print("Dataset options error:", error)
        car_data = None
        brands, fuel_types, transmissions, owners = [], [], [], []
        data_options_available = False

    ui.show_header(st.session_state.workflow_step)

    step = st.session_state.workflow_step

    if step == 1:
        car_details = ui.show_vehicle_details(
            car_data,
            brands,
            fuel_types,
            transmissions,
            owners,
            data_options_available,
            PRICE_MODEL_AVAILABLE
        )
        if car_details:
            handle_vehicle_details(car_details)

    elif step == 2:
        action = ui.show_exterior_inspection(
            st.session_state.base_price,
            st.session_state.damage_results,
            st.session_state.damage_analysis_done
        )

        if action:
            if action["action"] == "no_damage":
                st.session_state.damage_results = []
                st.session_state.damage_analysis_done = True
                st.session_state.exterior_repair_cost_input = 0.0
                go_to_step(3)

            elif action["action"] == "analyze":
                analyze_uploaded_images(action["uploaded_images"])
                st.rerun()

            elif action["action"] == "back":
                go_to_step(1)

            elif action["action"] == "next":
                go_to_step(3)

    elif step == 3:
        damage_counts = combine_damage_counts(st.session_state.damage_results)
        action = ui.show_mechanical_condition(
            st.session_state.base_price,
            damage_counts,
            st.session_state.exterior_repair_cost_input,
            st.session_state.condition_ratings,
            calculate_mechanical_deduction
        )

        if action:
            st.session_state.condition_ratings = action["ratings"]

            if action["action"] == "back":
                go_to_step(2)

            elif action["action"] == "next":
                go_to_step(4)

    elif step == 4:
        base_price = float(st.session_state.base_price)
        exterior_cost = float(st.session_state.exterior_repair_cost_input)
        ratings = st.session_state.condition_ratings
        damage_counts = combine_damage_counts(st.session_state.damage_results)

        mechanical_deduction, mechanical_breakdown = (
            calculate_mechanical_deduction(base_price, ratings)
        )
        total_deductions = exterior_cost + mechanical_deduction
        final_price = max(0, base_price - total_deductions)

        action = ui.show_final_valuation(
            st.session_state.car_details,
            base_price,
            exterior_cost,
            damage_counts,
            mechanical_deduction,
            mechanical_breakdown,
            total_deductions,
            final_price
        )

        if action == "edit":
            go_to_step(3)
        elif action == "new":
            for key, value in {
                "workflow_step": 1,
                "base_price": None,
                "car_details": None,
                "damage_results": [],
                "damage_analysis_done": False,
                "exterior_repair_cost_input": 0.0,
                "condition_ratings": {}
            }.items():
                st.session_state[key] = value
            st.rerun()

    ui.scroll_to_top()
    ui.show_footer()

if __name__ == "__main__":
    main()
