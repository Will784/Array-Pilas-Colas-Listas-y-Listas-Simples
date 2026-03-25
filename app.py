import streamlit as st
from hospital import SistemaTriageHospital, ArrayCamasUCI


st.set_page_config(
    page_title="Sistema Triage - Urgencias",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'IBM Plex Sans', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #0a1628 0%, #1a2744 50%, #0d2137 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        border-left: 5px solid #00d4ff;
        box-shadow: 0 4px 24px rgba(0,212,255,0.15);
    }
    .main-header h1 {
        color: #ffffff;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .main-header p {
        color: #7ecfff;
        margin: 0.3rem 0 0 0;
        font-size: 0.85rem;
        font-family: 'IBM Plex Mono', monospace;
    }

    /* Métricas de resumen */
    .metric-card {
        background: #0f1f35;
        border: 1px solid #1e3a5f;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        text-align: center;
        transition: border-color 0.2s;
    }
    .metric-card:hover { border-color: #00d4ff; }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        font-family: 'IBM Plex Mono', monospace;
        color: #00d4ff;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #7ecfff;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 0.2rem;
    }

    /* Camas UCI */
    .cama-libre {
        background: #0d2a1a;
        border: 2px solid #1a6b3a;
        border-radius: 8px;
        padding: 0.6rem;
        text-align: center;
        font-size: 0.7rem;
        color: #4ade80;
        font-family: 'IBM Plex Mono', monospace;
    }
    .cama-ocupada {
        background: #2a0d0d;
        border: 2px solid #8b1a1a;
        border-radius: 8px;
        padding: 0.6rem;
        text-align: center;
        font-size: 0.7rem;
        color: #f87171;
        font-family: 'IBM Plex Mono', monospace;
    }

    /* Cola de espera */
    .paciente-cola {
        background: #12213a;
        border-left: 4px solid #f59e0b;
        border-radius: 6px;
        padding: 0.7rem 1rem;
        margin-bottom: 0.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    /* Acciones */
    .accion-item {
        background: #0f1f35;
        border-left: 3px solid #6366f1;
        border-radius: 4px;
        padding: 0.5rem 0.8rem;
        margin-bottom: 0.4rem;
        font-size: 0.8rem;
        font-family: 'IBM Plex Mono', monospace;
        color: #c7d2fe;
    }
    .accion-timestamp {
        color: #6b7280;
        font-size: 0.7rem;
    }

    /* Personal médico */
    .medico-card {
        background: #12213a;
        border: 1px solid #1e3a5f;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.4rem;
    }

    /* Sección headers */
    .section-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: #00d4ff;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        border-bottom: 1px solid #1e3a5f;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
    }

    /* Badge de nivel de triage */
    .triage-1 { color: #ef4444; font-weight: 700; }
    .triage-2 { color: #f97316; font-weight: 700; }
    .triage-3 { color: #eab308; font-weight: 700; }
    .triage-4 { color: #3b82f6; font-weight: 700; }
    .triage-5 { color: #22c55e; font-weight: 700; }

    /* Historial intervenciones */
    .nodo-intervencion {
        background: #0f1f35;
        border: 1px solid #1e3a5f;
        border-radius: 6px;
        padding: 0.5rem 0.8rem;
        margin: 0.2rem 0;
        font-size: 0.8rem;
        position: relative;
    }
    .nodo-intervencion::before {
        content: "→";
        color: #00d4ff;
        margin-right: 0.5rem;
        font-family: 'IBM Plex Mono', monospace;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #080f1e;
        border-right: 1px solid #1e3a5f;
    }

    /* Botones */
    .stButton > button {
        background: #1a2744;
        color: #7ecfff;
        border: 1px solid #1e3a5f;
        border-radius: 6px;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.8rem;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: #00d4ff;
        color: #080f1e;
        border-color: #00d4ff;
    }

    /* Ocultar pie de Streamlit */
    footer { visibility: hidden; }
    #MainMenu { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


if "sistema" not in st.session_state:
    st.session_state.sistema = SistemaTriageHospital()
    st.session_state.mensaje_sistema = ""
    st.session_state.tipo_mensaje = "info"

sistema: SistemaTriageHospital = st.session_state.sistema


def set_mensaje(msg: str, tipo: str = "success"):
    st.session_state.mensaje_sistema = msg
    st.session_state.tipo_mensaje = tipo


st.markdown("""
<div class="main-header">
    <h1>Sistema de Triage y Flujo de Sala de Urgencias</h1>
    <p>ESTRUCTURAS DE DATOS: array · pila · cola · lista · lista simple enlazada</p>
</div>
""", unsafe_allow_html=True)


if st.session_state.mensaje_sistema:
    t = st.session_state.tipo_mensaje
    if t == "success":
        st.success(st.session_state.mensaje_sistema)
    elif t == "error":
        st.error(st.session_state.mensaje_sistema)
    elif t == "warning":
        st.warning(st.session_state.mensaje_sistema)
    else:
        st.info(st.session_state.mensaje_sistema)

resumen = sistema.obtener_resumen()
cols_metricas = st.columns(5)
metricas = [
    (resumen["camas_uci"]["ocupadas"],
     f"Camas UCI Ocupadas / {ArrayCamasUCI.TOTAL_CAMAS}"),
    (resumen["camas_uci"]["disponibles"], "Camas UCI Libres"),
    (resumen["cola_espera"]["pacientes_en_espera"], "En Cola de Espera"),
    (resumen["pila_deshacer"]["acciones_pendientes"], "Acciones en Pila"),
    (resumen["personal_medico"]["total_turno"], "Personal de Turno"),
]
for col, (val, lbl) in zip(cols_metricas, metricas):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{val}</div>
            <div class="metric-label">{lbl}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


with st.sidebar:
    st.markdown("### Panel de Acciones")
    st.markdown("---")

    with st.expander("Registrar Paciente", expanded=True):
        nombre_p = st.text_input("Nombre", key="reg_nombre",
                                  placeholder="Ej: Juan Pérez")
        edad_p = st.number_input("Edad", min_value=0, max_value=120,
                                  value=30, key="reg_edad")
        nivel_p = st.selectbox(
            "Nivel de Triage",
            options=[1, 2, 3, 4, 5],
            format_func=lambda x: {
                1: "🔴 1 - Crítico (UCI)",
                2: "🟠 2 - Urgente (UCI)",
                3: "🟡 3 - Urgente menor (UCI)",
                4: "🔵 4 - Menos urgente (Cola)",
                5: "🟢 5 - No urgente (Cola)",
            }[x],
            key="reg_nivel"
        )
        motivo_p = st.text_area("Motivo de consulta", key="reg_motivo",
                                 placeholder="Describe el motivo...", height=70)

        if st.button("Registrar", use_container_width=True, key="btn_registrar"):
            if nombre_p and motivo_p:
                p = sistema.registrar_paciente(nombre_p, int(edad_p),
                                               nivel_p, motivo_p)
                destino = "UCI" if nivel_p <= 3 else "Cola de espera"
                set_mensaje(f"Paciente {nombre_p} registrado → {destino}")
                st.rerun()
            else:
                set_mensaje("Completa nombre y motivo", "warning")
                st.rerun()

    st.markdown("---")

    with st.expander("Registrar Signo Vital"):
        pacientes_lista = sistema.listar_pacientes()
        if pacientes_lista:
            opciones_p = {f"{p['nombre']}": p['id']
                          for p in pacientes_lista}
            sel_p = st.selectbox("Paciente", list(opciones_p.keys()),
                                  key="sv_paciente")
            signo_sv = st.selectbox(
                "Signo Vital",
                ["Presión arterial", "Frecuencia cardíaca",
                 "Temperatura", "Saturación O2", "Frecuencia respiratoria",
                 "Glucemia"],
                key="sv_signo"
            )
            valor_sv = st.text_input("Valor", key="sv_valor",
                                      placeholder="Ej: 120/80 mmHg")

            if st.button("Guardar Signo Vital", use_container_width=True,
                          key="btn_sv"):
                if valor_sv:
                    id_p = opciones_p[sel_p]
                    ok = sistema.registrar_signo_vital(id_p, signo_sv, valor_sv)
                    if ok:
                        set_mensaje(f"{signo_sv} registrado para {sel_p}")
                        st.rerun()
                else:
                    set_mensaje(" Ingresa un valor", "warning")
                    st.rerun()
        else:
            st.info("No hay pacientes registrados")

    st.markdown("---")

    with st.expander("Agregar Intervención"):
        if pacientes_lista:
            sel_p2 = st.selectbox("Paciente", list(opciones_p.keys()),
                                   key="int_paciente")
            procedimientos = [
                "Examen de sangre", "Rayos X", "Tomografía",
                "Electrocardiograma", "Ecografía", "Diagnóstico médico",
                "Administración de medicamento", "Curación de herida",
                "Sutura", "Observación"
            ]
            proc_sel = st.selectbox("Procedimiento", procedimientos,
                                     key="int_proc")
            if st.button("Agregar", use_container_width=True, key="btn_int"):
                id_p = opciones_p[sel_p2]
                sistema.agregar_intervencion(id_p, proc_sel)
                set_mensaje(f"Intervención '{proc_sel}' agregada")
                st.rerun()
        else:
            st.info("No hay pacientes registrados")

    st.markdown("---")

    with st.expander("Sistema Deshacer (Pila)"):
        ultima = sistema.pila_deshacer.ver_ultima()
        if ultima:
            st.markdown(f"**Última acción:**")
            st.code(f"{ultima['tipo']}\n{ultima['descripcion']}\n {ultima['timestamp']}")
            if st.button("DESHACER última acción",
                          use_container_width=True, key="btn_deshacer",
                          type="primary"):
                resultado = sistema.deshacer_ultima_accion()
                set_mensaje(resultado["mensaje"],
                             "success" if resultado["exito"] else "error")
                st.rerun()
        else:
            st.info("Pila vacía - no hay acciones para deshacer")

    st.markdown("---")


    with st.expander("Gestionar Personal"):
        st.markdown("**Agregar al turno:**")
        nom_med = st.text_input("Nombre", key="med_nombre",
                                 placeholder="Dra. / Dr. ...")
        cargo_med = st.selectbox("Cargo", [
            "Médico Urgencias", "Médico General", "Médico Especialista",
            "Enfermero Jefe", "Enfermero", "Técnico Laboratorio"
        ], key="med_cargo")
        area_med = st.selectbox("Área", [
            "UCI", "Consulta", "Trauma", "Laboratorio", "Radiología"
        ], key="med_area")
        if st.button("Agregar médico", use_container_width=True,
                      key="btn_add_med"):
            if nom_med:
                ok = sistema.directorio_medico.agregar(nom_med, cargo_med,
                                                        area_med)
                if ok:
                    set_mensaje(f"{nom_med} agregado al turno")
                else:
                    set_mensaje("El médico ya está en el directorio", "warning")
                st.rerun()

        st.markdown("**Eliminar del turno:**")
        nom_del = st.text_input("Nombre a eliminar", key="med_del")
        if st.button("Eliminar", use_container_width=True, key="btn_del_med"):
            if nom_del:
                ok = sistema.directorio_medico.eliminar(nom_del)
                msg = f"{nom_del} eliminado del turno" if ok else "No encontrado"
                set_mensaje(msg, "success" if ok else "error")
                st.rerun()

    st.markdown("---")

    with st.expander("🏃 Atender Cola de Espera"):
        n_cola = sistema.cola_espera.tamanio()
        st.metric("Pacientes en cola", n_cola)
        if n_cola > 0:
            proximo = sistema.cola_espera.ver_primero()
            st.markdown(f"**Próximo:** {proximo.nombre} ({proximo.nivel_triage_texto()})")
            if st.button("Llamar siguiente", use_container_width=True,
                          key="btn_llamar"):
                p = sistema.atender_siguiente_en_cola()
                if p:
                    set_mensaje(f"{p.nombre} llamado desde sala de espera")
                    st.rerun()


tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Camas UCI",
    "Cola de Espera ",
    "Pila Acciones ",
    "Personal ",
    "Perfil Paciente"
])

with tab1:
    st.markdown('<div class="section-title">Unidad de Cuidados Intensivos — Array[15]</div>',
                unsafe_allow_html=True)

    st.markdown("""
    > **Estructura usada:** `Array de tamaño fijo` — 15 posiciones.
    > Acceso O(1) por índice. `None` = libre, `Paciente` = ocupada.
    """)

    camas = sistema.camas_uci.estado_todas()


    for fila in range(3):
        cols = st.columns(5)
        for col_idx in range(5):
            idx = fila * 5 + col_idx
            cama = camas[idx]
            with cols[col_idx]:
                if cama["ocupada"]:
                    pac = cama["paciente"]
                    nivel = pac["nivel_triage"]
                    color_borde = {1: "#ef4444", 2: "#f97316",
                                   3: "#eab308"}.get(nivel, "#ef4444")
                    st.markdown(f"""
                    <div style="background:#2a0d0d;border:2px solid {color_borde};
                    border-radius:8px;padding:0.6rem;text-align:center;
                    font-family:'IBM Plex Mono',monospace;">
                        <div style="font-size:1.2rem">🛏️</div>
                        <div style="color:#f87171;font-weight:700;font-size:0.75rem">
                            CAMA #{idx+1}
                        </div>
                        <div style="color:#fca5a5;font-size:0.65rem;
                        margin-top:0.3rem">{pac['nombre'][:14]}</div>
                        <div style="color:#f97316;font-size:0.6rem">
                            Triage {nivel}</div>
                    </div>
                    """, unsafe_allow_html=True)
           
                    if st.button(f"Alta #{idx+1}", key=f"alta_{idx}",
                                  use_container_width=True):
                        ok = sistema.dar_alta_paciente(pac["id"])
                        if ok:
                            set_mensaje(f"Alta dada a {pac['nombre']}")
                            st.rerun()
                else:
                    st.markdown(f"""
                    <div class="cama-libre">
                        <div style="font-size:1.2rem">🟢</div>
                        <div style="font-weight:700">CAMA #{idx+1}</div>
                        <div style="margin-top:0.3rem">LIBRE</div>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("Total camas", ArrayCamasUCI.TOTAL_CAMAS)
    with col_b:
        st.metric("Ocupadas", sistema.camas_uci.camas_ocupadas())
    with col_c:
        st.metric("Disponibles", sistema.camas_uci.camas_disponibles())


with tab2:
    st.markdown('<div class="section-title">Sala de Espera General — Cola FIFO (niveles 4 y 5)</div>',
                unsafe_allow_html=True)

    st.markdown("""
    > **Estructura usada:** `collections.deque` — Cola FIFO.
    > Pacientes de triage 4 y 5. Atendidos en **estricto orden de llegada**.
    """)

    pacientes_cola = sistema.cola_espera.listar()

    if not pacientes_cola:
        st.info("Sala de espera vacía — no hay pacientes en cola")
    else:
        st.markdown(f"**{len(pacientes_cola)} paciente(s) en espera:**")
        for pos, pac in enumerate(pacientes_cola, 1):
            nivel = pac["nivel_triage"]
            nivel_color = "#3b82f6" if nivel == 4 else "#22c55e"
            nivel_txt = "🔵 Menos urgente" if nivel == 4 else "🟢 No urgente"
            st.markdown(f"""
            <div class="paciente-cola">
                <div>
                    <span style="color:#f59e0b;font-family:'IBM Plex Mono',monospace;
                    font-weight:700;">#{pos}</span>
                    &nbsp;&nbsp;
                    <span style="color:#e2e8f0;font-weight:600">{pac['nombre']}</span>
                    <span style="color:#94a3b8;font-size:0.8rem">
                     — {pac['edad']} años — {pac['motivo'][:30]}...</span>
                </div>
                <div style="text-align:right">
                    <span style="color:{nivel_color};font-size:0.8rem;
                    font-weight:600">{nivel_txt}</span>
                    <br>
                    <span style="color:#6b7280;font-size:0.7rem;
                    font-family:'IBM Plex Mono',monospace">
                     {pac['hora_ingreso']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)


    st.markdown("---")
    st.markdown("**Representación visual de la cola:**")
    if pacientes_cola:
        cols_v = st.columns(min(len(pacientes_cola), 6))
        for i, (col_v, pac) in enumerate(zip(cols_v, pacientes_cola)):
            with col_v:
                es_primero = i == 0
                es_ultimo = i == len(pacientes_cola) - 1
                borde = "#00d4ff" if es_primero else "#f59e0b" if es_ultimo else "#1e3a5f"
                etq = "← SALE" if es_primero else "ENTRA →" if es_ultimo else ""
                st.markdown(f"""
                <div style="background:#12213a;border:2px solid {borde};
                border-radius:8px;padding:0.6rem;text-align:center;">
                    <div style="color:#e2e8f0;font-size:0.7rem;
                    font-weight:600">{pac['nombre'].split()[0]}</div>
                    <div style="color:#94a3b8;font-size:0.6rem">
                    T{pac['nivel_triage']}</div>
                    {f'<div style="color:{borde};font-size:0.6rem;margin-top:0.3rem">{etq}</div>' if etq else ''}
                </div>
                """, unsafe_allow_html=True)


with tab3:
    st.markdown('<div class="section-title">Sistema de Deshacer — Pila LIFO</div>',
                unsafe_allow_html=True)

    st.markdown("""
    > **Estructura usada:** `list` como Pila LIFO.
    > Cada acción médica se registra. El personal puede revertir la **última acción** inmediatamente.
    """)

    historial_acciones = sistema.pila_deshacer.historial()

    if not historial_acciones:
        st.info("La pila está vacía — no hay acciones registradas")
    else:
        st.markdown(f"**{len(historial_acciones)} acción(es) en la pila** *(la primera es la más reciente)*:")

        tipo_colores = {
            "REGISTRO_PACIENTE": "#22c55e",
            "SIGNO_VITAL": "#3b82f6",
            "DAR_ALTA": "#ef4444",
            "INTERVENCION": "#a855f7",
        }
        

        for i, accion in enumerate(historial_acciones):
            color = tipo_colores.get(accion["tipo"], "#6b7280")
            top_label = "⬆TOPE (será deshecha)" if i == 0 else f"Posición {i+1}"
            st.markdown(f"""
            <div style="background:#0f1f35;border-left:4px solid {color};
            border-radius:6px;padding:0.7rem 1rem;margin-bottom:0.5rem;">
                <div style="display:flex;justify-content:space-between;align-items:center">
                    <span style="color:#6b7280;font-size:0.7rem;
                    font-family:'IBM Plex Mono',monospace">
                    {top_label} | {accion['timestamp']}</span>
                </div>
                <div style="color:#c7d2fe;font-size:0.8rem;margin-top:0.3rem">
                {accion['descripcion']}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    col_des1, col_des2 = st.columns(2)
    with col_des1:
        if st.button("↩️ Deshacer última acción", use_container_width=True,
                      key="btn_deshacer_tab", type="primary"):
            resultado = sistema.deshacer_ultima_accion()
            set_mensaje(resultado["mensaje"],
                         "success" if resultado["exito"] else "error")
            st.rerun()
    with col_des2:
        st.metric("Acciones en pila", sistema.pila_deshacer.tamanio())


with tab4:
    st.markdown('<div class="section-title">Directorio de Personal de Turno — Lista Nativa Python</div>',
                unsafe_allow_html=True)

    st.markdown("""
    > **Estructura usada:** `list` nativa de Python.
    > Directorio dinámico: agregar, eliminar y buscar durante cambios de turno.
    """)

    personal = sistema.directorio_medico.listar()

    busqueda = st.text_input("Buscar personal", placeholder="Nombre...",
                              key="buscar_personal")
    if busqueda:
        resultado_b = sistema.directorio_medico.buscar(busqueda)
        if resultado_b:
            st.success(f"Encontrado: {resultado_b['nombre']} — {resultado_b['cargo']} ({resultado_b['area']})")
        else:
            st.warning("No se encontró ningún miembro con ese nombre")

    st.markdown(f"**{len(personal)} miembro(s) en turno:**")

    areas = ["Todos"] + list(set(p["area"] for p in personal))
    filtro_area = st.selectbox("Filtrar por área", areas, key="filtro_area")

    personal_filtrado = personal if filtro_area == "Todos" else [
        p for p in personal if p["area"] == filtro_area
    ]

    
    area_colores = {
        "UCI": "#ef4444",
        "Consulta": "#3b82f6",
        "Trauma": "#f97316",
        "Laboratorio": "#a855f7",
        "Radiología": "#06b6d4",
    }

    cols_med = st.columns(2)
    for i, p in enumerate(personal_filtrado):
        with cols_med[i % 2]:
            color = area_colores.get(p["area"], "#6b7280")
            st.markdown(f"""
            <div class="medico-card">
                <div style="display:flex;justify-content:space-between;
                align-items:center">
                    <div>
                     
                        <span style="color:#e2e8f0;font-weight:600;
                        margin-left:0.5rem">{p['nombre']}</span>
                    </div>
                    <span style="background:{color}22;color:{color};
                    border:1px solid {color};border-radius:4px;padding:0.15rem 0.5rem;
                    font-size:0.7rem;font-family:'IBM Plex Mono',monospace">
                    {p['area']}</span>
                </div>
                <div style="color:#94a3b8;font-size:0.8rem;margin-top:0.3rem">
                {p['cargo']}</div>
            </div>
            """, unsafe_allow_html=True)

with tab5:
    st.markdown('<div class="section-title">📋 Perfil del Paciente — Lista Simple Enlazada (Historial)</div>',
                unsafe_allow_html=True)

    st.markdown("""
    > **Estructura usada:** `Lista Simple (Singly Linked List)` para el historial de intervenciones.
    > Cada nodo es un procedimiento que apunta al siguiente: Triage → Examen → Diagnóstico...
    """)

    todos_pacientes = sistema.listar_pacientes()

    if not todos_pacientes:
        st.info("No hay pacientes registrados")
    else:
        opciones_perfil = {f"{p['nombre']}": p['id']
                           for p in todos_pacientes}
        sel_perfil = st.selectbox("Seleccionar paciente", list(opciones_perfil.keys()),
                                   key="sel_perfil")
        id_sel = opciones_perfil[sel_perfil]
        paciente_obj = sistema.obtener_paciente(id_sel)

        if paciente_obj:
            datos = paciente_obj.to_dict()
            nivel_txt = paciente_obj.nivel_triage_texto()
            nivel_col = {1: "#ef4444", 2: "#f97316", 3: "#eab308",
                         4: "#3b82f6", 5: "#22c55e"}.get(datos["nivel_triage"], "#fff")

       
            col_p1, col_p2, col_p3 = st.columns(3)
            with col_p1:
                st.markdown(f"""
                <div style="background:#12213a;border:1px solid #1e3a5f;
                border-radius:10px;padding:1rem">
                    <div style="color:#7ecfff;font-size:0.7rem;
                    text-transform:uppercase;letter-spacing:1px">Paciente</div>
                    <div style="color:#e2e8f0;font-size:1.2rem;
                    font-weight:700;margin-top:0.3rem">{datos['nombre']}</div>
                    <div style="color:#94a3b8">{datos['edad']} años</div>
                    <div style="color:#94a3b8;font-size:0.8rem;margin-top:0.5rem">
                    Ingreso: {datos['hora_ingreso']}</div>
                </div>
                """, unsafe_allow_html=True)

            with col_p2:
                st.markdown(f"""
                <div style="background:#12213a;border:1px solid #1e3a5f;
                border-radius:10px;padding:1rem">
                    <div style="color:#7ecfff;font-size:0.7rem;
                    text-transform:uppercase;letter-spacing:1px">Triage</div>
                    <div style="color:{nivel_col};font-size:1.1rem;
                    font-weight:700;margin-top:0.3rem">{nivel_txt}</div>
                    <div style="color:#94a3b8;font-size:0.8rem;
                    margin-top:0.5rem">{datos['motivo']}</div>
                </div>
                """, unsafe_allow_html=True)

            with col_p3:
                sv = datos.get("signos_vitales", {})
                sv_html = "".join([
                    f'<div style="color:#94a3b8;font-size:0.8rem">'
                    f'<span style="color:#7ecfff">{k}:</span> {v}</div>'
                    for k, v in sv.items()
                ]) if sv else '<div style="color:#6b7280;font-size:0.8rem">Sin registros</div>'
                st.markdown(f"""
                <div style="background:#12213a;border:1px solid #1e3a5f;
                border-radius:10px;padding:1rem">
                    <div style="color:#7ecfff;font-size:0.7rem;
                    text-transform:uppercase;letter-spacing:1px">Signos Vitales</div>
                    <div style="margin-top:0.5rem">{sv_html}</div>
                </div>
                """, unsafe_allow_html=True)


            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**Historial de Intervenciones — Lista Simple Enlazada:**")
            st.markdown("> *Cada procedimiento es un nodo que apunta al siguiente*")

            historial = datos.get("historial", [])
            if historial:

                cols_nodos = st.columns(min(len(historial), 4))
                for i, nodo in enumerate(historial):
                    with cols_nodos[i % 4]:
                        es_cabeza = i == 0
                        borde = "#00d4ff" if es_cabeza else "#6366f1"
                        etiqueta = "CABEZA" if es_cabeza else f"Nodo {i+1}"
                        st.markdown(f"""
                        <div style="background:#0f1f35;border:2px solid {borde};
                        border-radius:8px;padding:0.7rem;text-align:center;
                        position:relative">
                            <div style="color:{borde};font-size:0.6rem;
                            font-family:'IBM Plex Mono',monospace;
                            text-transform:uppercase">{etiqueta}</div>
                            <div style="color:#e2e8f0;font-size:0.75rem;
                            font-weight:600;margin:0.3rem 0">
                            {nodo['procedimiento']}</div>
                            <div style="color:#6b7280;font-size:0.65rem;
                            font-family:'IBM Plex Mono',monospace">
                             {nodo['timestamp']}</div>
                            {'' if i == len(historial)-1 else
                            '<div style="color:#00d4ff;font-size:0.8rem;margin-top:0.3rem">→ next</div>'}
                        </div>
                        """, unsafe_allow_html=True)
                        if (i + 1) % 4 == 0 and i < len(historial) - 1:
                            st.markdown("")

                cadena = " → ".join([h["procedimiento"] for h in historial])
                st.markdown("---")
                st.markdown(f"**Cadena de intervenciones:**")
                st.code(cadena, language=None)
            else:
                st.info("Sin intervenciones registradas")