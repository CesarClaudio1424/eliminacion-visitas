import time
import streamlit as st
import requests

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
API_BASE = "https://api.simpliroute.com/v1"
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3
RETRY_BASE_DELAY = 2
BATCH_SIZE = 500

# ---------------------------------------------------------------------------
# Estilos
# ---------------------------------------------------------------------------
def css(dark):
    bg     = "#0e1117" if dark else "#f5f7fb"
    text   = "#e0e0e0" if dark else "#1a1a1a"
    label  = "#7b8cff" if dark else "#2A2BA1"
    iborder= "#3a3f4b" if dark else "#e0e3ea"
    ibg    = "#1a1e2a" if dark else "white"
    uborder= "#3a3f4b" if dark else "#d0d5dd"
    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="st-"] {{ font-family: 'Inter', sans-serif; }}
    #MainMenu, header, footer {{ visibility: hidden; }}
    .stApp {{ background: {bg}; color: {text}; }}
    .block-container {{ padding-top: 1rem !important; padding-bottom: 1rem !important; }}

    .sr-header {{
        background: linear-gradient(135deg, #2A2BA1 0%, #1a1b6b 100%);
        padding: 1.5rem 2rem 1.2rem 2rem; border-radius: 0.8rem;
        text-align: center; margin-bottom: 1rem;
    }}
    .sr-header h1 {{ color: white; font-size: 1.5rem; font-weight: 700; margin: 0; letter-spacing: -0.02em; }}
    .sr-header p  {{ color: rgba(255,255,255,0.7); font-size: 0.85rem; margin: 0.2rem 0 0 0; }}

    .sr-stat {{
        background: linear-gradient(135deg, #369CFF 0%, #2A2BA1 100%);
        color: white; padding: 0.8rem 1rem; border-radius: 0.6rem;
        text-align: center; margin-bottom: 0.5rem;
    }}
    .sr-stat-number {{ font-size: 1.6rem; font-weight: 700; line-height: 1; }}
    .sr-stat-label  {{ font-size: 0.75rem; opacity: 0.85; margin-top: 0.15rem; }}

    .sr-label {{
        font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
        letter-spacing: 0.05em; color: {label}; margin-bottom: 0.3rem;
    }}

    button[data-testid="stBaseButton-primary"] {{
        background: linear-gradient(135deg, #2A2BA1 0%, #1a1b6b 100%) !important;
        color: white !important; border: none !important; border-radius: 0.5rem !important;
        padding: 0.6rem 2rem !important; font-weight: 600 !important;
        font-size: 0.9rem !important; width: 100% !important;
    }}
    button[data-testid="stBaseButton-primary"]:hover {{
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(42, 43, 161, 0.35) !important;
    }}

    .stTextInput > div > div > input {{
        border-radius: 0.5rem !important; border: 1.5px solid {iborder} !important;
        background: {ibg} !important; color: {text} !important;
        padding: 0.6rem 0.8rem !important; font-size: 0.9rem !important;
    }}
    .stTextInput > div > div > input:focus {{
        border-color: #2A2BA1 !important;
        box-shadow: 0 0 0 3px rgba(42, 43, 161, 0.15) !important;
    }}
    .stTextArea > div > div > textarea {{
        border-radius: 0.5rem !important; border: 1.5px solid {iborder} !important;
        background: {ibg} !important; color: {text} !important;
        padding: 0.6rem 0.8rem !important; font-size: 0.9rem !important;
    }}
    .stTextArea > div > div > textarea:focus {{
        border-color: #2A2BA1 !important;
        box-shadow: 0 0 0 3px rgba(42, 43, 161, 0.15) !important;
    }}
    .stProgress > div > div > div {{
        background: linear-gradient(90deg, #2A2BA1, #369CFF) !important;
        border-radius: 1rem !important;
    }}
    .sr-tip {{
        background: {"#1a2a1e" if dark else "#edf7f0"};
        border-left: 3px solid #29AB55; padding: 0.5rem 0.8rem;
        border-radius: 0 0.4rem 0.4rem 0; font-size: 0.8rem; color: {text}; margin: 0.5rem 0;
    }}
    .sr-tip-warn {{
        background: {"#2a1a1a" if dark else "#fff3f3"};
        border-left: 3px solid #d32f2f; padding: 0.5rem 0.8rem;
        border-radius: 0 0.4rem 0.4rem 0; font-size: 0.8rem; color: {text}; margin: 0.5rem 0;
    }}
    .sr-result-err {{
        background: {"#2a1a1e" if dark else "#fdedf0"};
        color: {"#ff6b6b" if dark else "#d32f2f"};
        padding: 0.3rem 0.6rem; border-radius: 0.4rem;
        font-size: 0.82rem; margin-bottom: 0.2rem;
    }}
    .sr-guide {{
        background: {"#1a1e2a" if dark else "#f0f2ff"};
        border: 1px solid {"#2a2f3f" if dark else "#d0d5ff"};
        border-radius: 0.6rem; padding: 1rem 1.2rem; margin-bottom: 0.8rem;
    }}
    .sr-guide h4 {{ color: {label}; margin: 0 0 0.5rem 0; font-size: 0.9rem; }}
    .sr-step {{ display: flex; align-items: flex-start; gap: 0.6rem; margin-bottom: 0.5rem; }}
    .sr-step-num {{
        background: linear-gradient(135deg, #2A2BA1 0%, #369CFF 100%);
        color: white; width: 1.4rem; height: 1.4rem; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 0.7rem; font-weight: 700; flex-shrink: 0; margin-top: 0.1rem;
    }}
    .sr-step-text {{ font-size: 0.82rem; color: {text}; line-height: 1.4; }}
    .sr-step-text strong {{ color: {label}; }}
    .stElementContainer {{ margin-bottom: 0.3rem !important; }}
    a {{ color: {label} !important; }}
    [data-testid="stNotification"] p, .stAlert p {{ color: {text} !important; }}
    </style>
    """


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------
def bulk_delete_visits(token, visit_ids):
    """POST /v1/bulk/delete/visits/ con lista de IDs."""
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json",
    }
    url = f"{API_BASE}/bulk/delete/visits/"
    payload = {"visits": visit_ids}

    for attempt in range(MAX_RETRIES + 1):
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
            if r.status_code in (200, 204):
                return True, ""
            if r.status_code >= 500 and attempt < MAX_RETRIES:
                time.sleep(RETRY_BASE_DELAY * (2 ** attempt))
                continue
            return False, f"HTTP {r.status_code}: {r.text[:200]}"
        except requests.exceptions.RequestException as e:
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_BASE_DELAY * (2 ** attempt))
                continue
            return False, f"Error de conexion: {str(e)}"
    return False, "Reintentos agotados"


def validar_token(token):
    try:
        r = requests.get(
            f"{API_BASE}/accounts/me/",
            headers={"Authorization": f"Token {token}"},
            timeout=REQUEST_TIMEOUT,
        )
        if r.status_code == 200:
            data = r.json()
            return True, data.get("email", "")
        return False, f"HTTP {r.status_code}"
    except requests.exceptions.RequestException as e:
        return False, str(e)


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------
def render_header():
    st.markdown(
        '<div class="sr-header"><h1>Eliminacion de Visitas</h1>'
        '<p>Elimina visitas en bloque via API SimpliRoute</p></div>',
        unsafe_allow_html=True,
    )


def render_label(text):
    st.markdown(f'<div class="sr-label">{text}</div>', unsafe_allow_html=True)


def render_tip(text, warning=False):
    cls = "sr-tip-warn" if warning else "sr-tip"
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)


def render_stat(number, label):
    return (
        f'<div class="sr-stat">'
        f'<div class="sr-stat-number">{number}</div>'
        f'<div class="sr-stat-label">{label}</div></div>'
    )


def render_error(text):
    st.markdown(f'<div class="sr-result-err">&#x2717; {text}</div>', unsafe_allow_html=True)


def render_guide():
    steps = [
        '<strong>Ingresa tu token</strong> de API SimpliRoute y valida la cuenta.',
        '<strong>Pega los IDs</strong> de visita a eliminar, uno por linea.',
        '<strong>Procesa</strong> — se envian en lotes de 500 via bulk delete.',
    ]
    steps_html = "".join(
        f'<div class="sr-step"><div class="sr-step-num">{i}</div>'
        f'<div class="sr-step-text">{t}</div></div>'
        for i, t in enumerate(steps, 1)
    )
    with st.expander("Guia rapida", expanded=False):
        st.markdown(
            f'<div class="sr-guide">{steps_html}</div>'
            f'<div class="sr-tip"><strong>Tip:</strong> Puedes copiar IDs directamente desde Excel, uno por fila.</div>',
            unsafe_allow_html=True,
        )


def _update_counter(placeholder, current, total):
    placeholder.markdown(
        f'<div class="sr-stat" style="padding:0.4rem 0.6rem;">'
        f'<div class="sr-stat-number" style="font-size:1.1rem;">{current}/{total}</div></div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
def main():
    st.set_page_config(
        page_title="Eliminacion de Visitas",
        page_icon="🗑️",
        layout="centered",
    )

    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False
    if "cuenta_validada" not in st.session_state:
        st.session_state.cuenta_validada = False
    if "cuenta_email" not in st.session_state:
        st.session_state.cuenta_email = ""

    dark = st.session_state.dark_mode
    st.markdown(css(dark), unsafe_allow_html=True)

    # Toggle tema (esquina superior derecha via sidebar)
    with st.sidebar:
        icon = "☀️" if dark else "🌙"
        label = "Modo claro" if dark else "Modo oscuro"
        if st.button(f"{icon} {label}", use_container_width=True):
            st.session_state.dark_mode = not dark
            st.rerun()

    render_header()
    render_guide()

    # --- Token ---
    render_label("Token de API")
    col_token, col_btn = st.columns([4, 1])
    with col_token:
        token = st.text_input("Token", type="password", label_visibility="collapsed",
                              placeholder="Ingresa tu token de SimpliRoute")
    with col_btn:
        validar = st.button("Validar", use_container_width=True)

    if validar and token and token.strip():
        with st.spinner("Validando..."):
            ok, info = validar_token(token.strip())
        if ok:
            st.session_state.cuenta_validada = True
            st.session_state.cuenta_email = info
        else:
            st.session_state.cuenta_validada = False
            st.error(f"Token invalido: {info}")

    if not token or not token.strip():
        render_tip("Ingresa tu token de API de SimpliRoute para continuar.")
        st.stop()

    if st.session_state.cuenta_validada:
        st.success(f"Cuenta validada: {st.session_state.cuenta_email}")

    # --- IDs de visitas ---
    render_label("IDs de visita (uno por linea)")
    datos = st.text_area(
        "IDs",
        placeholder="200189436\n200189437\n200189438",
        label_visibility="collapsed",
        height=220,
    )

    if not datos or not datos.strip():
        render_tip("Pega los IDs de visita a eliminar, uno por linea.")
        st.stop()

    # Parsear y validar
    lineas = [l.strip() for l in datos.strip().splitlines() if l.strip()]
    visit_ids = []
    errores_formato = []

    for i, linea in enumerate(lineas, 1):
        # Tomar solo el primer campo si hay tabs/espacios
        valor = linea.split()[0] if linea.split() else linea
        if not valor.isdigit():
            errores_formato.append(f"Linea {i}: '{linea[:40]}' no es un ID numerico valido")
        else:
            visit_ids.append(int(valor))

    if errores_formato:
        for err in errores_formato:
            render_error(err)

    # Deduplicar conservando orden
    seen = set()
    visit_ids_uniq = [v for v in visit_ids if not (v in seen or seen.add(v))]
    duplicados = len(visit_ids) - len(visit_ids_uniq)

    if not visit_ids_uniq:
        render_tip("<strong>Sin IDs validos.</strong> Revisa el formato de los datos.", warning=True)
        st.stop()

    total = len(visit_ids_uniq)
    lotes = (total + BATCH_SIZE - 1) // BATCH_SIZE

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(render_stat(total, "visitas a eliminar"), unsafe_allow_html=True)
    with col2:
        st.markdown(render_stat(lotes, "lotes"), unsafe_allow_html=True)
    with col3:
        st.markdown(render_stat(duplicados, "duplicados omitidos"), unsafe_allow_html=True)

    if duplicados > 0:
        render_tip(f"Se omitieron {duplicados} IDs duplicados.")

    render_tip(
        "<strong>Atencion:</strong> Esta accion es <strong>irreversible</strong>. "
        "Las visitas eliminadas no pueden recuperarse.",
        warning=True,
    )

    if not st.button("Eliminar visitas", type="primary", key="btn_eliminar"):
        st.stop()

    # --- Procesamiento ---
    batches = [visit_ids_uniq[i:i + BATCH_SIZE] for i in range(0, total, BATCH_SIZE)]

    col_barra, col_cnt = st.columns([5, 1])
    with col_barra:
        barra = st.progress(0, text="Eliminando visitas...")
    with col_cnt:
        cnt = st.empty()
        _update_counter(cnt, 0, lotes)

    contenedor_errores = st.container()

    exitosos_ids = 0
    fallidos = []

    for i, batch in enumerate(batches):
        ok, detalle = bulk_delete_visits(token.strip(), batch)
        procesados = i + 1

        if ok:
            exitosos_ids += len(batch)
        else:
            fallidos.append((batch, detalle))
            with contenedor_errores:
                render_error(f"Lote {procesados} ({len(batch)} visitas) — {detalle}")

        barra.progress(procesados / lotes, text="Eliminando visitas...")
        _update_counter(cnt, procesados, lotes)

    barra.progress(1.0, text="Finalizado")

    visitas_fallidas = sum(len(b) for b, _ in fallidos)
    if exitosos_ids > 0:
        st.success(f"{exitosos_ids} visitas eliminadas correctamente")
    if fallidos:
        st.error(f"{visitas_fallidas} visitas fallaron en {len(fallidos)} lotes")


if __name__ == "__main__":
    main()
