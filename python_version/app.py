import streamlit as st
import numpy as np
import plotly.graph_objects as go

# Configuración de página
st.set_page_config(page_title="Simulador de Radar: Análisis Cartesiano vs. Polar", layout="wide")

st.title("Simulador de Radar: Análisis Cartesiano vs. Polar")

# Fórmulas de renderizado
st.markdown(r"""
**Lógica Matemática Central:**
- Ecuación Cartesiana: $y = 2x^2 - 1$
- Ecuación Polar: $r(\theta) = \frac{\sin(\theta) + \sqrt{\sin^2(\theta) + 8\cos^2(\theta)}}{4\cos^2(\theta)}$

**Área de Barrido (Polar):**
Para demostrar la eficacia algorítmica y geométrica, el sistema calcula el área bajo la curva utilizando dos métodos simultáneos:
1. **Integral Doble 2D (Fuerza Bruta):** $ \iint r \, dr \, d\theta $
2. **Integral Simple 1D (Optimizada con Regla del Trapecio):** $ \frac{1}{2} \int _{\theta_{inicial}}^{\theta_{final}} [r(\theta)]^2 d\theta $
""")

st.sidebar.header("Controles del Radar")

# Interruptor de visualización
sistema_vis = st.sidebar.radio(
    "Sistema de Visualización",
    ("Plano Polar", "Plano Cartesiano")
)

# Interruptor de renderizado
render_mode = st.sidebar.radio(
    "Modo de Renderizado del Área",
    ("Continuo (Integral 1D)", "Diferencial (Integral Doble 2D)")
)

# Controles deslizantes para theta
theta_inicial_deg = st.sidebar.slider("Ángulo Inicial (\u03B8\u2080 en grados)", min_value=0, max_value=360, value=0, step=1)
theta_final_deg = st.sidebar.slider("Ángulo Final (\u03B8\u2081 en grados)", min_value=0, max_value=360, value=180, step=1)

# Lógica principal del radar
r_max = 50.0 # Límite de alcance del radar

@st.cache_data
def calcular_radio(theta_rad):
    cos_t = np.cos(theta_rad)
    sin_t = np.sin(theta_rad)
    
    # Manejar las asíntotas (cos(theta) cerca a 0) calculando el límite
    # Utilizando np.where o una máscara para evitar la división por cero real
    
    with np.errstate(divide='ignore', invalid='ignore'):
        # Evaluamos r
        # limit as theta -> 3pi/2 is r=1, limit as theta -> pi/2 is r=infinity
        # La ecuación general
        r = (sin_t + np.sqrt(sin_t**2 + 8 * cos_t**2)) / (4 * cos_t**2)
        
    # Corregir indeterminaciones matemáticas exactas cerca de cos(theta)=0
    # cos(theta) = 0 ocurre en pi/2 y 3pi/2
    # cerca de 3pi/2 (270 grados), sin(theta) = -1. El límite de la función es 1.
    # cerca de pi/2 (90 grados), sin(theta) = 1. El límite es +infinito.
    
    # Aplicar el límite numérico para 270 grados
    mask_270 = np.isclose(np.mod(theta_rad, 2*np.pi), 1.5*np.pi, atol=1e-4)
    r[mask_270] = 1.0
    
    # Truncar el radio al radar alcance máximo
    r = np.where(np.isnan(r), r_max, r)
    r = np.clip(r, -r_max, r_max)
    
    return r

@st.cache_data
def get_full_trajectory():
    # Ángulos para la curva completa
    theta_full_deg = np.linspace(0, 360, 1800) # Reducido a 1800 para más fluidez visual
    theta_full_rad = np.radians(theta_full_deg)
    r_full = calcular_radio(theta_full_rad)

    # Para cartesianno
    x_full = r_full * np.cos(theta_full_rad)
    y_full = r_full * np.sin(theta_full_rad)
    return theta_full_deg, theta_full_rad, r_full, x_full, y_full

theta_full_deg, theta_full_rad, r_full, x_full, y_full = get_full_trajectory()

# Generar puntos del barrido (para graficar y área)
# Asegurarse que el barrido siga la convención circular
if theta_inicial_deg <= theta_final_deg:
    theta_sweep_deg = np.linspace(theta_inicial_deg, theta_final_deg, max(100, int(theta_final_deg - theta_inicial_deg) * 10))
else:
    # Si inicial > final, barremos pasando por el 0 (o 360)
    theta_sweep_deg = np.linspace(theta_inicial_deg, theta_final_deg + 360, max(100, int(theta_final_deg + 360 - theta_inicial_deg) * 10))

theta_sweep_rad = np.radians(theta_sweep_deg)
r_sweep = calcular_radio(theta_sweep_rad)

# Cálculo riguroso del Área Polar usando la fórmula y la regla del trapecio (Método 1D)
integrand = 0.5 * (r_sweep**2)
area_polar_1d = np.trapz(integrand, theta_sweep_rad)

# Cálculo por Fuerza Bruta (Integral Doble 2D)
# Aproximando ∬ r dr dθ
area_polar_2d = 0.0
pasos_r = 100 # Resolucion radial por 'rebanada'
if len(theta_sweep_rad) > 1:
    d_theta = theta_sweep_rad[1] - theta_sweep_rad[0]
    for r_max_theta in r_sweep:
        if r_max_theta > 0:
            d_r = r_max_theta / pasos_r
            # Por cada rebanada angular, iteramos el radio de 0 a r_max_theta
            r_current = 0.0
            for _ in range(pasos_r):
                # Regla del trapecio para el diferencial dr:
                # area = 0.5 * (r_actual + r_siguiente) * dr * dtheta
                r_next = r_current + d_r
                area_polar_2d += 0.5 * (r_current + r_next) * d_r * d_theta
                r_current = r_next

# Cálculo del margen de error
error_absoluto = abs(area_polar_1d - area_polar_2d)

# Renderizado de métricas comparativas
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Área (Método 1D Optimizado)", value=f"{area_polar_1d:.6f}")
with col2:
    st.metric(label="Área (Integral Doble 2D)", value=f"{area_polar_2d:.6f}")
with col3:
    st.metric(label="Margen de Error", value=f"{error_absoluto:.6f}")

# Gráfica Plotly
fig = go.Figure()

if sistema_vis == "Plano Cartesiano":
    x_sweep = r_sweep * np.cos(theta_sweep_rad)
    y_sweep = r_sweep * np.sin(theta_sweep_rad)
    
    # Trayectoria Completa
    fig.add_trace(go.Scatter(
        x=x_full, y=y_full,
        mode='lines',
        name='Trayectoria Completa',
        line=dict(color='rgba(150, 150, 150, 0.4)', width=2)
    ))
    
    # Área Bajo la Curva
    if render_mode == "Continuo (Integral 1D)":
        fig.add_trace(go.Scatter(
            x=x_sweep, y=y_sweep,
            mode='lines',
            name='Área Bajo la Curva (Sector)',
            fill='tozeroy',
            line=dict(color='rgba(44, 130, 201, 1)', width=3),
            fillcolor='rgba(44, 130, 201, 0.3)'
        ))
    else:
        # Modo Diferencial (Puntos 2D)
        x_points = []
        y_points = []
        for r_max_t, theta_rad in zip(r_sweep, theta_sweep_rad):
            if r_max_t > 0:
                d_r = r_max_t / pasos_r
                r_curr = 0.0
                for _ in range(pasos_r):
                    mid_r = r_curr + d_r / 2
                    x_points.append(mid_r * np.cos(theta_rad))
                    y_points.append(mid_r * np.sin(theta_rad))
                    r_curr += d_r
        fig.add_trace(go.Scatter(
            x=x_points, y=y_points,
            mode='markers',
            name='Elementos Diferenciales 2D',
            marker=dict(color='rgba(44, 130, 201, 0.6)', size=3)
        ))
    
    # Proporciones iguales y estilo
    fig.update_layout(
        yaxis=dict(
            scaleanchor="x",
            scaleratio=1,
            zeroline=True,
            showgrid=True,
            tickmode='linear',
            title='Y'
        ),
        xaxis=dict(
            zeroline=True,
            showgrid=True,
            tickmode='linear',
            title='X'
        ),
        title='Vista en el Plano Cartesiano',
        plot_bgcolor='rgba(240, 240, 240, 0.5)',
        height=600,
        hovermode="x"
    )

elif sistema_vis == "Plano Polar":
    # Trayectoria Completa Polar
    fig.add_trace(go.Scatterpolar(
        r=r_full,
        theta=theta_full_deg,
        mode='lines',
        name='Trayectoria Completa',
        line=dict(color='rgba(150, 150, 150, 0.4)', width=2)
    ))
    
    # Sector Barrido Radial
    if render_mode == "Continuo (Integral 1D)":
        # Cerramos el barrido hacia el origen para el fill 'toself'
        r_sweep_closed = np.concatenate(([0], r_sweep, [0]))
        theta_sweep_closed_deg = np.concatenate(([theta_sweep_deg[0]], theta_sweep_deg, [theta_sweep_deg[-1]]))
        
        fig.add_trace(go.Scatterpolar(
            r=r_sweep_closed,
            theta=theta_sweep_closed_deg,
            mode='lines',
            name='Área Barrida',
            fill='toself',
            line=dict(color='rgba(207, 0, 15, 1)', width=2),
            fillcolor='rgba(207, 0, 15, 0.3)'
        ))
    else:
        # Modo Diferencial (Puntos 2D)
        r_points = []
        theta_points = []
        for r_max_t, theta_deg in zip(r_sweep, theta_sweep_deg):
            if r_max_t > 0:
                d_r = r_max_t / pasos_r
                r_curr = 0.0
                for _ in range(pasos_r):
                    mid_r = r_curr + d_r / 2
                    r_points.append(mid_r)
                    theta_points.append(theta_deg)
                    r_curr += d_r
        fig.add_trace(go.Scatterpolar(
            r=r_points,
            theta=theta_points,
            mode='markers',
            name='Elementos Diferenciales 2D',
            marker=dict(color='rgba(207, 0, 15, 0.6)', size=3)
        ))
    
    # Precisión Visual Polar
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                showticklabels=True,
                showgrid=True,
                range=[0, min(max(np.max(r_sweep)*1.2, 5), r_max)]
            ),
            angularaxis=dict(
                visible=True,
                showticklabels=True,
                showgrid=True,
                direction="counterclockwise"
            )
        ),
        title='Vista en el Plano Polar',
        height=600
    )

st.plotly_chart(fig, use_container_width=True)
