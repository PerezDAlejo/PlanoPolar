# Simulador de Radar: Análisis Cartesiano vs. Polar 📡

Este proyecto es una aplicación interactiva diseñada para modelar la propagación de un radar, permitiendo visualizar y comparar matemáticamente su comportamiento en el **Plano Cartesiano** y el **Plano Polar**.

## 🌐 Versión Web (GitHub Pages)

La aplicación cuenta con una versión puramente web construida en HTML, CSS y JavaScript (con soporte de Plotly.js para las gráficas).

> **👉 Puedes acceder a la simulación en vivo aquí:**  
> [https://PerezDAlejo.github.io/PlanoPolar/web_version/](https://PerezDAlejo.github.io/PlanoPolar/web_version/)

_(Nota: Una vez que GitHub Pages compile tu sitio, el enlace superior estará activo)._

### Características de la Versión Web:

- **Diseño Responsivo:** Funciona a la perfección tanto en dispositivos móviles como en computadoras de escritorio.
- **Intercesión Dinámica:** Permite manipular los ángulos de barrido en tiempo real.
- **Lógica Matemática Rigurosa:** Cálculo asintótico cuando $\cos(\theta) = 0$ e integración del área precisa mediante la Regla del Trapecio.

---

## 🐍 Versión en Python (Streamlit)

Para aquellos que deseen ejecutar el entorno de simulación original en Python (basado en `NumPy` y `Streamlit`), el código fuente se encuentra en la carpeta `/python_version`.

### Instrucciones para ejecución local (Python):

1. Asegúrate de tener Python instalado.
2. Navega a la carpeta correspondiente: `cd python_version`
3. Instala las dependencias: `pip install -r requirements.txt`
4. Ejecuta el servidor de interfaz: `streamlit run app.py`

## Lógica Matemática 📐

- **Ecuación Cartesiana Base:** $y = 2x^2 - 1$
- **Ecuación Polar Equivalente:** $r(\theta) = \frac{\sin(\theta) + \sqrt{\sin^2(\theta) + 8\cos^2(\theta)}}{4\cos^2(\theta)}$
- **Área de Sector Polar:** Área $= \frac{1}{2}\int [r(\theta)]^2 d\theta$
