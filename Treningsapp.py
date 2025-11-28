import streamlit as st
import pandas as pd
from datetime import date

# -------------------------------
# Konfig
# -------------------------------
st.set_page_config(
    page_title="Strong Dad 15-minutters",
    page_icon="💪",
)

LOG_FILE = "strong_dad_log.csv"

# -------------------------------
# Definer økter
# -------------------------------

WORKOUTS = {
    "A – Push (bryst/press/core)": {
        "id": "A",
        "goal": "Fokus på bryst, skuldre, triceps og press-styrke.",
        "main_lift": "Benkpress EMOM 6 min (4–6 reps @ RPE 8)",
        "superset": [
            "Push-ups med vektvest (eller vanlig) – 8–12 reps",
            "Kabelroing eller manualroing – 10–12 reps",
        ],
        "finisher": "Dip hold + dips i 3 minutter (20 sek hold + 5 dips, gjenta).",
    },
    "B – Pull (rygg/biceps/kjerne)": {
        "id": "B",
        "goal": "Rygg, lats, biceps og grepsstyrke.",
        "main_lift": "Pull-ups EMOM 6 min (3–7 reps avhengig av nivå, evt. med strikk/vekt).",
        "superset": [
            "Stangroing – 6–8 reps",
            "Biceps curls med manualer – 10–12 reps",
        ],
        "finisher": "Farmer carry med 10 kg manualer + evt. vektvest i 3 minutter.",
    },
    "C – Legs (quads/glutes/hamstrings)": {
        "id": "C",
        "goal": "Bein, rumpe og bakside lår.",
        "main_lift": "Knebøy eller frontbøy EMOM 6 min (4–7 reps @ RPE 8).",
        "superset": [
            "Rumensk markløft (stang) – 8–10 reps",
            "Bulgarsk split squat (manualer) – 6–8 per ben",
        ],
        "finisher": "Wall sit + hoppende knebøy i 3 minutter (20 sek sit, 10 sek hopp, gjenta).",
    },
    "D – Fullkropp (pump + puls)": {
        "id": "D",
        "goal": "Fullkropp, både styrke og puls.",
        "main_lift": "Markløft EMOM 6 min (3–4 tunge reps eller 6 middels reps).",
        "superset": [
            "Militærpress (stang) – 6 reps",
            "Pull-ups – 4–6 reps",
        ],
        "finisher": "3 min kondisjon: enten mølle (2 min rolig + 1 min all-out) "
                    "eller spinningsykkel i 30/15-intervaller.",
    },
}

# -------------------------------
# Hjelpefunksjoner for logging
# -------------------------------

def load_log() -> pd.DataFrame:
    try:
        df = pd.read_csv(LOG_FILE)
        # Konverter dato tilbake til date
        df["date"] = pd.to_datetime(df["date"]).dt.date
        return df
    except FileNotFoundError:
        return pd.DataFrame(
            columns=[
                "date",
                "workout_id",
                "workout_name",
                "main_lift",
                "main_lift_weight",
                "main_lift_reps",
                "amrap_rounds",
                "finisher_intensity",
                "rpe_overall",
                "notes",
            ]
        )


def append_log(entry: dict):
    df = load_log()
    df = pd.concat([df, pd.DataFrame([entry])], ignore_index=True)
    df.to_csv(LOG_FILE, index=False)


# -------------------------------
# Sidebar – Navigasjon
# -------------------------------

st.sidebar.title("Strong Dad 💪")
st.sidebar.write("15-minuttersøkter for en travel pappa.")

view = st.sidebar.radio(
    "Velg visning",
    ["Dagens økt", "Historikk & progresjon"],
)

selected_workout_name = st.sidebar.selectbox(
    "Velg økt",
    list(WORKOUTS.keys()),
)

selected_workout = WORKOUTS[selected_workout_name]

# -------------------------------
# Hovedvisning: Dagens økt
# -------------------------------

if view == "Dagens økt":
    st.title("Strong Dad – 15-minuttersøkt")
    st.subheader(selected_workout_name)
    st.caption(selected_workout["goal"])

    st.markdown("### 🔹 Struktur på økten")
    st.markdown("**Total tid:** ca. 15–17 minutter")
    st.markdown("1. Hovedløft – 6 min EMOM\n"
                "2. Supersett – 6 min AMRAP\n"
                "3. Finisher – 3 min")

    st.markdown("### 💥 Hovedløft (6 min EMOM)")
    st.write(selected_workout["main_lift"])

    st.markdown("### 🧱 Supersett (6 min AMRAP)")
    for i, line in enumerate(selected_workout["superset"], start=1):
        st.write(f"- {line}")

    st.markdown("### 🔥 Finisher (3 min)")
    st.write(selected_workout["finisher"])

    st.markdown("---")
    st.markdown("## 📝 Logg økten")

    today = date.today()

    with st.form("log_form"):
        log_date = st.date_input("Dato", value=today)
        st.markdown("#### Hovedløft")
        main_weight = st.number_input(
            "Vekt på stang / totalbelastning (kg)",
            min_value=0.0,
            step=2.5,
            value=0.0,
        )
        main_reps = st.text_input(
            "Reps per sett (skriv f.eks. '6,6,5,5,5,5')",
            value="",
            help="Skriv hvor mange reps du tok hvert minutt i EMOM-en.",
        )

        st.markdown("#### Supersett & finisher")
        amrap_rounds = st.number_input(
            "Antall runder i AMRAP (supersett-delen)",
            min_value=0,
            step=1,
            value=0,
        )
        finisher_intensity = st.slider(
            "Hvor hard føltes finisheren? (1–10)",
            min_value=1,
            max_value=10,
            value=7,
        )

        rpe_overall = st.slider(
            "Total RPE for økten (1 = veldig lett, 10 = maks)",
            min_value=1,
            max_value=10,
            value=8,
        )

        notes = st.text_area(
            "Notater (valgﬁritt)",
            placeholder="F.eks. 'Sovet lite, litt tung i dag', eller 'Klarte flere pullups enn sist!'.",
        )

        submitted = st.form_submit_button("Lagre økt ✅")

        if submitted:
            entry = {
                "date": log_date,
                "workout_id": selected_workout["id"],
                "workout_name": selected_workout_name,
                "main_lift": selected_workout["main_lift"],
                "main_lift_weight": main_weight,
                "main_lift_reps": main_reps,
                "amrap_rounds": amrap_rounds,
                "finisher_intensity": finisher_intensity,
                "rpe_overall": rpe_overall,
                "notes": notes,
            }
            append_log(entry)
            st.success("Økten er lagret! 💾")
            st.balloons()

# -------------------------------
# Historikk & progresjon
# -------------------------------

if view == "Historikk & progresjon":
    st.title("Historikk & progresjon")
    df = load_log()

    if df.empty:
        st.info("Ingen økter logget enda. Gjennomfør og logg en økt under 'Dagens økt' først 💪")
    else:
        # Filtre
        col1, col2 = st.columns(2)
        with col1:
            workout_filter = st.multiselect(
                "Filtrer på økt-type",
                options=df["workout_name"].unique(),
                default=list(df["workout_name"].unique()),
            )
        with col2:
            date_filter = st.date_input(
                "Vis fra dato",
                value=min(df["date"]),
            )

        mask = (df["workout_name"].isin(workout_filter)) & (df["date"] >= date_filter)
        filtered = df.loc[mask].sort_values("date", ascending=False)

        st.markdown("### 📅 Loggede økter")
        st.dataframe(
            filtered[
                [
                    "date",
                    "workout_name",
                    "main_lift_weight",
                    "main_lift_reps",
                    "amrap_rounds",
                    "finisher_intensity",
                    "rpe_overall",
                    "notes",
                ]
            ],
            use_container_width=True,
        )

        st.markdown("### 📊 Enkle nøkkeltall")
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Antall økter logget", len(filtered))
        with col_b:
            st.metric("Snitt RPE", round(filtered["rpe_overall"].mean(), 1))
        with col_c:
            st.metric("Snitt AMRAP-runder", round(filtered["amrap_rounds"].mean(), 1))

        # Eksempel: utvikling i hovedløft-vekt per økt-type
        st.markdown("### 📈 Progresjon i hovedløft (per økt-type)")
        for w_name in filtered["workout_name"].unique():
            sub = filtered[filtered["workout_name"] == w_name].sort_values("date")
            st.markdown(f"**{w_name}**")
            if len(sub) > 1:
                # Enkel linjeplot via Streamlit (index som x-akse)
                st.line_chart(
                    sub.set_index("date")["main_lift_weight"],
                    height=200,
                )
            else:
                st.write("For lite data til å vise graf ennå – logg noen flere økter 😄")
