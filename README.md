# 🏗️ Sistema Automatizado de Seguimiento de Avance Físico y Control de Seguridad (EPP) con IA

**Curso:** Herramientas de Desarrollo Profesional Civil – Sección 49745 (UTP – Piura)  
**Docente:** Ing. Helmer Sernaque Barrantes  
**Caso de Estudio:** Vivienda Unifamiliar de 2 Niveles – Urb. Los Álamos (Piura, Perú)  
**Autor:** Brayan Joel Acosta Paico y equipo  

---

## 📌 Descripción General
Solución automatizada desarrollada en Python y Google Colab que procesa **30 fotografías secuenciales de obra** mediante Inteligencia Artificial Multimodal, validando esquemas JSON con `pydantic` y cruzando los resultados mediante reglas determinísticas frente a un cronograma de **30 partidas constructivas** (Niveles 1 y 2). Incluye un tablero interactivo nativo (`ipywidgets` + `matplotlib`) para supervisión humana (*human-in-the-loop*) y emisión automática de informes ejecutivos en Word (`python-docx`).

## 📂 Archivos del Repositorio
* `PROYECTO_FINAL_obraIA_LosAlamos.ipynb`: Cuaderno completo ejecutable en Google Colab con las 2 etapas e interfaz interactiva.
* `parte1_vision.py`: Procesamiento de imágenes, validación de esquema JSON con `pydantic`, tolerancia a fallos con reintentos y exportación a `reporte_avance.xlsx`.
* `obraia_parte2.py`: Cálculo determinístico de avance planificado vs. ejecutado, generación de alertas (atraso >10%, fallos de EPP, falta de evidencia) y creación de `informe_semanal.docx`.
* `cronograma.xlsx`: Programación contractual de las 30 partidas de obra.
* `reporte_avance.xlsx`: Base de datos estructurada extraída de las 30 fotografías.
* `informe_semanal.docx`: Reporte ejecutivo semanal validado por el Ingeniero Residente.

## 📊 Resultados de Validación Piloto
* **Error Promedio Absoluto (MAE) en Avance:** `1.7%` frente al criterio del ingeniero residente.
* **Precisión en Detección de EPP:** `100%` en la muestra evaluada.
* **Ahorro de Tiempo:** `92%` (de 150 minutos semanales manuales a 12 minutos con validación interactiva).
* **Costo Operativo:** `~$0.0048 USD` por fotografía (`$0.14 USD` por lote semanal de 30 fotos).
