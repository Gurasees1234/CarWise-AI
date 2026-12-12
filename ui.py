import streamlit as st
import streamlit.components.v1 as components
from contextlib import contextmanager


@contextmanager
def spinner(message):
    with st.spinner(message):
        yield


def show_error(message):
    st.error(message)


def show_success(message):
    st.success(message)


def setup_page():
    st.set_page_config(
        page_title="CarWise AI | Smart Vehicle Intelligence",
        page_icon="🚘",
        layout="wide",
        initial_sidebar_state="collapsed"
    )

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp {
        background: radial-gradient(ellipse at top left, #172c4d 0%, transparent 42%), #0b1220;
        color: #f1f5f9;
    }
    .block-container { max-width: 1250px; padding-top: 2rem; padding-bottom: 3rem; }
    header[data-testid="stHeader"] { background: transparent; }
    .hero {
        background: linear-gradient(120deg, #172d50, #10213b 60%, #123b5a);
        border: 1px solid #29496c; border-radius: 22px;
        padding: 36px; margin-bottom: 30px;
    }
    .hero-tag {
        color: #60c7ff; font-size: 12px; font-weight: 700;
        letter-spacing: 2px; text-transform: uppercase;
    }
    .hero h1 { color: #fff; font-size: 42px; font-weight: 800; margin: 12px 0 8px; }
    .hero p { color: #c4d3e5; font-size: 15px; margin-bottom: 0; }
    .section-heading { font-size: 23px; font-weight: 700; color: #f8fafc; margin: 12px 0 5px; }
    .section-subtitle { color: #94a3b8; font-size: 13px; margin-bottom: 22px; }
    .info-card {
        background: linear-gradient(135deg, #17263b, #111d30);
        border: 1px solid #2a405c; border-radius: 16px; padding: 22px; margin: 12px 0;
    }
    .price-card {
        background: linear-gradient(120deg, #123c56, #142c4c);
        border: 1px solid #2875a0; border-radius: 18px; padding: 26px; margin-top: 22px;
    }
    .price-label { color: #a8cce5; font-size: 13px; font-weight: 600; }
    .price-value { color: #fff; font-size: 38px; font-weight: 800; margin: 8px 0; }
    .price-note { color: #a8cce5; font-size: 12px; }
    div[data-testid="stForm"] {
        background: #111d30; border: 1px solid #2b405c;
        border-radius: 18px; padding: 22px;
    }
    div[data-testid="stTextInput"] input, div[data-testid="stNumberInput"] input {
        background: #1a2a40; border: 1px solid #354a64; border-radius: 9px; color: white;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background: #1a2a40; border-color: #354a64; border-radius: 9px;
    }
    label { color: #dbeafe !important; font-weight: 500 !important; }
    .stButton > button, .stFormSubmitButton > button {
        background: linear-gradient(100deg, #1677d2, #259be8);
        color: white; border: none; border-radius: 10px;
        padding: 11px 20px; font-weight: 700; transition: 0.2s ease;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        background: linear-gradient(100deg, #258fe8, #45b3ff);
        border: none; transform: translateY(-1px);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px; background: #111d30; border: 1px solid #263b55;
        padding: 9px; border-radius: 13px;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent; border-radius: 9px; color: #aabbd0; padding: 12px 20px;
    }
    .stTabs [aria-selected="true"] { background: #1b4c78 !important; color: white !important; }
    div[data-testid="stFileUploader"] {
        background: #111d30; border: 1px dashed #426384; border-radius: 14px; padding: 15px;
    }
    div[data-testid="stMetric"] {
        background: #14253b; border: 1px solid #2d4968; border-radius: 13px; padding: 17px;
    }
    hr { border-color: #293d56; }
    footer { visibility: hidden; }
    </style>
    """, unsafe_allow_html=True)


def show_header(step):
    st.markdown("""
    <div class="hero">
        <div class="hero-tag">AI Powered Automotive Intelligence</div>
        <h1>🚘 CarWise AI</h1>
        <p>Smarter car valuations. Intelligent damage detection.
        Make better decisions when buying or selling used cars.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Complete Vehicle Valuation</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Follow the steps to generate your vehicle condition report.</div>',
        unsafe_allow_html=True
    )

    step_names = [
        "Vehicle Details",
        "Exterior Inspection",
        "Mechanical Condition",
        "Final Valuation"
    ]

    st.progress(step / 4)
    st.caption(f"Step {step} of 4 — {step_names[step - 1]}")


def scroll_to_top():
    if st.session_state.get("scroll_to_top", False):
        components.html("""
        <script>
            function scrollPageToTop() {
                const parentWindow = window.parent;
                const parentDocument = parentWindow.document;

                parentWindow.scrollTo({
                    top: 0,
                    behavior: "smooth"
                });

                const main = parentDocument.querySelector("section.main");
                if (main) {
                    main.scrollTo({
                        top: 0,
                        behavior: "smooth"
                    });
                }

                const appView = parentDocument.querySelector(
                    '[data-testid="stAppViewContainer"]'
                );

                if (appView) {
                    appView.scrollTo({
                        top: 0,
                        behavior: "smooth"
                    });
                }
            }

            setTimeout(scrollPageToTop, 500);
        </script>
        """, height=0)

        st.session_state.scroll_to_top = False


def show_vehicle_details(car_data, brands, fuel_types, transmissions,
                         owners, data_available, model_available):
    st.markdown("### 🚘 Step 1: Vehicle Information")

    if not data_available:
        st.error("Could not load the vehicle dataset.")
        return None

    if not model_available:
        st.error("Price prediction model is unavailable.")
        return None

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Vehicle Information")
        brand = st.selectbox("Manufacturer", brands, key="wizard_brand")

        available_models = sorted(
            car_data.loc[
                car_data["Brand"].astype(str).str.strip().str.casefold()
                == brand.strip().casefold(),
                "model"
            ].dropna().astype(str).str.strip().unique()
        )

        if available_models:
            car_model = st.selectbox(
                "Car Model", available_models, key=f"wizard_model_{brand}"
            )
        else:
            car_model = None
            st.warning("No models available for this manufacturer.")

        year = st.number_input(
            "Manufacturing Year",
            min_value=1990,
            max_value=2024,
            value=2018,
            step=1,
            key="wizard_year"
        )

        km_driven = st.number_input(
            "Kilometres Driven",
            min_value=0,
            value=45000,
            step=1000,
            key="wizard_km"
        )

    with col2:
        st.markdown("#### Vehicle Specifications")
        fuel = st.selectbox("Fuel Type", fuel_types, key="wizard_fuel")
        transmission = st.selectbox(
            "Transmission", transmissions, key="wizard_transmission"
        )
        owner = st.selectbox("Previous Owners", owners, key="wizard_owner")

    if st.button(
        "Continue to Exterior Inspection →",
        use_container_width=True,
        disabled=not car_model
    ):
        return {
            "Brand": brand,
            "model": car_model,
            "Year": int(year),
            "kmDriven": int(km_driven),
            "Transmission": transmission,
            "Owner": owner,
            "FuelType": fuel
        }

    return None


def show_exterior_inspection(base_price, damage_results, analysis_done):
    st.markdown("### 🔍 Step 2: Exterior Condition")
    st.info(
        f"Your base vehicle estimate is ₹{base_price:,.0f}. "
        "Now let's inspect its exterior condition."
    )

    choice = st.radio(
        "How would you like to proceed?",
        [
            "Upload photos for damage inspection",
            "No visible damage — car is in good condition"
        ],
        key="inspection_choice"
    )

    uploaded_images = []

    if choice == "No visible damage — car is in good condition":
        st.success("No exterior damage has been reported.")
        analysis_done = True
    else:
        uploaded_images = st.file_uploader(
            "Upload clear photographs of your vehicle",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key="wizard_damage_upload"
        )

        st.caption(
            "Upload images showing scratches, dents, broken lights "
            "or other visible exterior damage."
        )

        if uploaded_images and st.button(
            "Analyze Vehicle Damage",
            use_container_width=True
        ):
            return {
                "action": "analyze",
                "uploaded_images": uploaded_images
            }

        if damage_results:
            st.markdown("#### Inspection Results")

            for result in damage_results:
                with st.expander(result["filename"], expanded=True):
                    col1, col2 = st.columns(2)

                    with col1:
                        st.image(
                            result["original_image"],
                            caption="Original Image",
                            use_container_width=True
                        )

                    with col2:
                        st.image(
                            result["annotated_image"],
                            caption="Detected Damage",
                            use_container_width=True
                        )

                    st.write("Detected damage:", result["damage_counts"])

    col1, col2 = st.columns(2)

    with col1:
        back_clicked = st.button("← Back", use_container_width=True)

    with col2:
        next_clicked = st.button(
            "Continue to Mechanical Condition →",
            use_container_width=True,
            disabled=not (analysis_done or bool(damage_results))
        )

    if back_clicked:
        return {"action": "back"}

    if next_clicked:
        if choice == "No visible damage — car is in good condition":
            return {"action": "no_damage"}

        return {"action": "next"}

    return None


def show_mechanical_condition(base_price, damage_counts, exterior_cost,
                              saved_ratings, calculate_deduction):
    st.markdown("### ⚙️ Step 3: Mechanical Condition")
    st.write(
        "Select the condition of each component based on your inspection "
        "or the information provided by the vehicle owner."
    )

    st.warning(
        "These are user-reported conditions. CarWise AI does not "
        "mechanically diagnose the engine, gearbox, brakes or tyres."
    )

    st.markdown("#### Exterior Repair Estimate")

    if damage_counts:
        st.write("Detected damage:", damage_counts)
    else:
        st.success("No visible exterior damage reported.")

    exterior_cost = st.number_input(
        "Estimated exterior repair cost (₹)",
        min_value=0.0,
        step=500.0,
        value=float(exterior_cost),
        key="exterior_repair_cost_input"
    )

    st.caption(
        "This is a suggested estimate based on detected damage. "
        "Edit it to reflect actual repair quotations."
    )

    st.divider()
    st.markdown("#### Mechanical Component Assessment")

    condition_ratings = {}

    for component in ["Engine", "Transmission", "Brakes", "Tyres"]:
        condition_ratings[component] = st.selectbox(
            f"{component} condition",
            ["Good", "Average", "Poor"],
            index=["Good", "Average", "Poor"].index(
                saved_ratings.get(component, "Good")
            ),
            key=f"condition_{component}"
        )

    mechanical_deduction, mechanical_breakdown = calculate_deduction(
        base_price, condition_ratings
    )

    st.markdown("#### Estimated Mechanical Adjustments")

    for component, details in mechanical_breakdown.items():
        st.write(
            f"**{component}:** {details['condition']} — "
            f"{details['percentage']:.1f}% adjustment "
            f"(₹{details['deduction']:,.0f})"
        )

    st.metric(
        "Total estimated mechanical adjustment",
        f"₹{mechanical_deduction:,.0f}"
    )

    col1, col2 = st.columns(2)

    with col1:
        back_clicked = st.button("← Back", use_container_width=True)

    with col2:
        next_clicked = st.button(
            "Generate Final Valuation →",
            use_container_width=True
        )

    if back_clicked:
        return {
            "action": "back",
            "exterior_cost": exterior_cost,
            "ratings": condition_ratings
        }

    if next_clicked:
        return {
            "action": "next",
            "exterior_cost": exterior_cost,
            "ratings": condition_ratings
        }

    return {
        "action": None,
        "exterior_cost": exterior_cost,
        "ratings": condition_ratings
    }


def show_final_valuation(car_details, base_price, exterior_cost,
                         damage_counts, mechanical_deduction,
                         mechanical_breakdown, total_deductions, final_price):
    st.markdown("### 📊 Step 4: Final Vehicle Valuation")

    st.markdown(
        f"""
        <div class="price-card">
            <div class="price-label">FINAL INDICATIVE VEHICLE VALUATION</div>
            <div class="price-value">₹{final_price:,.0f}</div>
            <div class="price-note">
                Calculated using the base AI estimate and condition adjustments.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("#### Price Breakdown")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Base AI Price", f"₹{base_price:,.0f}")

    with col2:
        st.metric("Exterior Repair Estimate", f"₹{exterior_cost:,.0f}")

    col3, col4 = st.columns(2)

    with col3:
        st.metric("Mechanical Adjustment", f"₹{mechanical_deduction:,.0f}")

    with col4:
        st.metric("Total Deductions", f"₹{total_deductions:,.0f}")

    st.divider()
    st.markdown("#### Vehicle Condition Report")

    st.write(
        "**Vehicle:**",
        f"{car_details['Brand']} {car_details['model']}"
    )

    st.write("**Manufacturing year:**", car_details["Year"])
    st.write("**Kilometres driven:**", f"{car_details['kmDriven']:,} km")

    st.markdown("#### Exterior Inspection")

    if damage_counts:
        st.json(damage_counts)
    else:
        st.success("No visible exterior damage reported.")

    st.markdown("#### Mechanical Assessment")

    for component, details in mechanical_breakdown.items():
        st.write(
            f"**{component}:** {details['condition']} "
            f"— estimated adjustment ₹{details['deduction']:,.0f}"
        )

    st.divider()

    st.caption(
        "This valuation is an indicative estimate based on historical "
        "vehicle listing data, visual damage detections and user-reported "
        "mechanical condition. It is not a professional inspection, "
        "repair quotation or guaranteed market price."
    )

    col1, col2 = st.columns(2)

    with col1:
        edit_clicked = st.button(
            "← Edit Condition Details",
            use_container_width=True
        )

    with col2:
        new_clicked = st.button(
            "Start New Valuation",
            use_container_width=True
        )

    if edit_clicked:
        return "edit"

    if new_clicked:
        return "new"

    return None


def show_footer():
    st.divider()

    st.markdown(
        """
        <div style="text-align:center; color:#8193aa; padding:15px;">
            <b style="color:#c7d8ed;">🚘 CarWise AI</b><br>
            Smart Car Price Prediction & Damage Detection<br>
            <small>AI-powered insights for smarter vehicle decisions.</small>
        </div>
        """,
        unsafe_allow_html=True
    )
