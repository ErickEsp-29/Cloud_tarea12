import os
from datetime import datetime, timezone

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

DEFAULT_SUPABASE_URL = "https://yxwwticwcrahxpknpqxg.supabase.co"
DEFAULT_SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inl4d3d0aWN3Y3JhaHhwa25wcXhnIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODA0NTQwNjksImV4cCI6MjA5NjAzMDA2OX0.q5JHqcc1PrDQ0Hod9y0wcgZMzTW-yslyrrRWETTf4TI"

SUPABASE_URL = os.getenv("SUPABASE_URL", DEFAULT_SUPABASE_URL)
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", DEFAULT_SUPABASE_ANON_KEY)
TABLE_NAME = os.getenv("SUPABASE_TABLE", "users_measurements")

supabase = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)


def bmi_category(value: float) -> str:
    if value < 18.5:
        return "Bajo peso"
    if value < 25:
        return "Normal"
    if value < 30:
        return "Sobrepeso"
    return "Obesidad"


def compute_bmi(weight_kg: float, height_m: float) -> float:
    if height_m <= 0:
        raise ValueError("La altura debe ser mayor a cero")
    return round(weight_kg / (height_m * height_m), 2)


def insert_measurement(user_id: str, email: str, weight_kg: float, height_m: float, image_path: str = "") -> dict:
    bmi_value = compute_bmi(weight_kg, height_m)
    payload = {
        "user_id": user_id,
        "email": email,
        "weight_kg": weight_kg,
        "height_m": height_m,
        "bmi": bmi_value,
        "bmi_category": bmi_category(bmi_value),
        "image_path": image_path or None,
    }
    response = supabase.table(TABLE_NAME).insert(payload).execute()
    return response.data


def fetch_measurements(limit: int = 100) -> list:
    response = supabase.table(TABLE_NAME).select("*").order("created_at", desc=True).limit(limit).execute()
    return response.data or []


st.set_page_config(page_title="Cloud Lab - Supabase Analytics", layout="wide")

if "session" not in st.session_state:
    st.session_state.session = None
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = None


def show_auth_screen() -> None:
    st.title("🔐 Acceso a la aplicación")
    st.caption("Primero autentica tu cuenta para ver el dashboard y el análisis.")

    mode = st.radio("¿Qué deseas hacer?", ["Iniciar sesión", "Registrarse"], horizontal=True)
    email = st.text_input("Correo", placeholder="alumno@ejemplo.com")
    password = st.text_input("Contraseña", type="password")

    if mode == "Registrarse":
        if st.button("Crear cuenta"):
            try:
                result = supabase.auth.sign_up({"email": email, "password": password})
                if getattr(result, "user", None):
                    st.success("Cuenta creada. Si tu proyecto requiere confirmación, revisa tu correo.")
                else:
                    st.warning("No fue posible crear la cuenta; revisa la configuración de Supabase Auth.")
            except Exception as exc:
                st.error(f"Error al registrarse: {exc}")
    else:
        if st.button("Entrar"):
            try:
                result = supabase.auth.sign_in_with_password({"email": email, "password": password})
                if getattr(result, "session", None):
                    st.session_state.session = result.session
                    st.success("Sesión iniciada correctamente.")
                    st.rerun()
                else:
                    st.warning("Credenciales inválidas o configuración de Auth incompleta.")
            except Exception as exc:
                st.error(f"Error al iniciar sesión: {exc}")

    st.info("Una vez autenticado, podrás registrar mediciones, ver gráficos y actualizar el análisis.")


if st.session_state.session is None:
    show_auth_screen()
    st.stop()

st.title("📊 Dashboard de mediciones con Supabase")
st.caption("Aplicación pública para registrar datos, autenticarse y visualizar métricas actualizadas automáticamente.")

if st.button("Cerrar sesión"):
    try:
        supabase.auth.sign_out()
    except Exception:
        pass
    st.session_state.session = None
    st.session_state.last_refresh = None
    st.rerun()

st.write("""
Esta app usa Supabase como backend y puede desplegarse en Streamlit Cloud. También está lista para que un job de Databricks
inserte nuevas mediciones cada minuto.
""")

col1, col2 = st.columns([1.2, 1])

with col1:
    st.subheader("Registrar medición")
    with st.form("measurement_form"):
        user_id = st.text_input("ID de usuario", value="student_01")
        email = st.text_input("Correo", value="student@demo.com")
        weight_kg = st.number_input("Peso (kg)", min_value=30.0, max_value=180.0, value=72.0, step=0.1)
        height_m = st.number_input("Altura (m)", min_value=1.0, max_value=2.5, value=1.72, step=0.01)
        image_path = st.text_input("Ruta de imagen (opcional)", value="")
        submitted = st.form_submit_button("Guardar registro")

    if submitted:
        try:
            inserted = insert_measurement(user_id, email, weight_kg, height_m, image_path)
            st.success("Registro insertado correctamente en Supabase.")
            st.json(inserted)
            st.session_state.last_refresh = datetime.now(timezone.utc).isoformat()
        except Exception as exc:
            st.error(f"No se pudo guardar el dato: {exc}")

with col2:
    st.subheader("Resumen rápido")
    data = fetch_measurements(10)
    if data:
        df = pd.DataFrame(data)
        df["created_at"] = pd.to_datetime(df["created_at"], utc=True)
        st.metric("Registros recientes", len(df))
        st.metric("BMI promedio", round(df["bmi"].mean(), 2))
        st.metric("Peso promedio (kg)", round(df["weight_kg"].mean(), 2))
        st.dataframe(df[["id", "user_id", "email", "weight_kg", "bmi", "bmi_category", "created_at"]].head(10), use_container_width=True)
    else:
        st.info("Aún no hay datos para mostrar.")

st.divider()

st.subheader("Área de análisis")
refresh_btn = st.button("Actualizar análisis")
if refresh_btn or st.session_state.last_refresh:
    data = fetch_measurements(100)
    if data:
        df = pd.DataFrame(data)
        df["created_at"] = pd.to_datetime(df["created_at"], utc=True)
        st.caption(f"Última actualización: {st.session_state.last_refresh or datetime.now(timezone.utc).isoformat()}")

        category_counts = df["bmi_category"].value_counts().sort_index()
        fig, ax = plt.subplots()
        category_counts.plot(kind="bar", ax=ax, color=["#4C72B0", "#55A868", "#C44E52", "#CCB974"])
        ax.set_title("Distribución por categoría BMI")
        ax.set_ylabel("Cantidad")
        ax.tick_params(axis="x", rotation=45)
        st.pyplot(fig)

        fig2, ax2 = plt.subplots()
        df.plot(x="created_at", y="weight_kg", kind="line", ax=ax2, marker="o")
        ax2.set_title("Evolución del peso")
        ax2.set_ylabel("Peso (kg)")
        st.pyplot(fig2)

        st.dataframe(df[["id", "user_id", "email", "weight_kg", "height_m", "bmi", "bmi_category", "created_at"]], use_container_width=True)
    else:
        st.info("No hay datos disponibles todavía.")
else:
    st.info("Pulsa el botón para cargar y visualizar los datos generados por el job.")
