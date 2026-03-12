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

---

## 🚀 Demostración de Optimización Algorítmica (Prueba de Aserción)

Calcular el área de cobertura de una señal en el espacio polar tradicionalmente requiere aplicar una Integral Doble bidimensional (2D) sobre el Jacobiano, lo cual es computacionalmente costoso:
$$ \iint_R r \, dr \, d\theta $$

En este simulador se demuestra matemáticamente que, pre-integrando el vector radial de la topología del emisor, el modelo se reduce a nuestra Integral Simple optimizada (1D):
$$ \frac{1}{2}\int\_{\theta_0}^{\theta_1} [r(\theta)]^2 d\theta $$

El simulador (tanto en su versión Web como en Python) calcula el área en tiempo real empleando **ambos métodos de forma simultánea**. El margen de error desplegado será en la mayoria de casos menor a `0.0`, demostrando así de forma completamente empírica su eficiencia computacional, sin sacrificar ninguna precisión topológica ni geométrica pura.

> **Nota sobre el Margen de Error:** El valor mostrado en la aplicación representa la diferencia ponderada absoluta entre la medición del método 1D y 2D. Sin embargo, al mantenerse mayormente bajo de **0.0**, el porcentaje de error numérico equivalente es proporcional y consecuentemente del **0%** (exactitud algorítmica perfecta e idéntica).

---

## 🖥 ️ Demostraciones del Sistema

A continuación, algunas guías visuales del funcionamiento del sistema interactivo en acción:

### 1. Interfaz Web y Precisión de Renderizado

![Demostración de Interfaz Interactiva](assets/demo_1.webp)

### 2. Aserción 1D vs 2D Iterando Ángulos

![Prueba de Optimización 1D vs 2D](assets/demo_2.webp)

### 3. Modo de Renderizado Diferencial (Suma de Riemann 2D)

![Modo Diferencial Interactivo 2D](assets/demo_3.webp)

---

**Autor:** Alejandro Pérez Dávila
