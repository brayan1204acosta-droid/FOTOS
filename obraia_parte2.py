import difflib
import pandas as pd
from docx import Document

def crear_cronograma_ejemplo(ruta: str = "cronograma.xlsx"):
    # Adaptado con las 30 partidas completas para que ninguna quede sin planificar
    datos = [
        {"partida": "Terreno baldío y habilitación inicial", "inicio": "2026-10-01", "fin": "2026-10-01"},
        {"partida": "Limpieza del terreno", "inicio": "2026-10-01", "fin": "2026-10-01"},
        {"partida": "Excavación de zanjas", "inicio": "2026-10-02", "fin": "2026-10-02"},
        {"partida": "Compactación de fondo", "inicio": "2026-10-03", "fin": "2026-10-03"},
        {"partida": "Solado de concreto simple", "inicio": "2026-10-03", "fin": "2026-10-03"},
        {"partida": "Encofrado de sobrecimientos", "inicio": "2026-10-04", "fin": "2026-10-04"},
        {"partida": "Vaciado de sobrecimientos", "inicio": "2026-10-05", "fin": "2026-10-05"},
        {"partida": "Impermeabilización y primera hilada", "inicio": "2026-10-06", "fin": "2026-10-06"},
        {"partida": "Mechas de anclaje", "inicio": "2026-10-07", "fin": "2026-10-07"},
        {"partida": "Encofrado de columnas", "inicio": "2026-10-08", "fin": "2026-10-08"},
        {"partida": "Vaciado de columnas", "inicio": "2026-10-09", "fin": "2026-10-09"},
        {"partida": "Desencofrado de columnas", "inicio": "2026-10-10", "fin": "2026-10-10"},
        {"partida": "Encofrado de losa primer nivel", "inicio": "2026-10-11", "fin": "2026-10-11"},
        {"partida": "Colocación de ladrillos de techo", "inicio": "2026-10-12", "fin": "2026-10-12"},
        {"partida": "Acero estructural de losa", "inicio": "2026-10-13", "fin": "2026-10-13"},
        {"partida": "Instalaciones empotradas en losa", "inicio": "2026-10-14", "fin": "2026-10-14"},
        {"partida": "Acero de temperatura", "inicio": "2026-10-15", "fin": "2026-10-15"},
        {"partida": "Vaciado de losa primer nivel", "inicio": "2026-10-16", "fin": "2026-10-16"},
        {"partida": "Curado de losa", "inicio": "2026-10-17", "fin": "2026-10-24"},
        {"partida": "Replanteo segundo nivel", "inicio": "2026-10-25", "fin": "2026-10-25"},
        {"partida": "Muros portantes segundo nivel", "inicio": "2026-10-26", "fin": "2026-10-26"},
        {"partida": "Columnas y parapetos segundo nivel", "inicio": "2026-10-27", "fin": "2026-10-27"},
        {"partida": "Encofrado de techo final", "inicio": "2026-10-28", "fin": "2026-10-28"},
        {"partida": "Acero e instalaciones de azotea", "inicio": "2026-10-29", "fin": "2026-10-29"},
        {"partida": "Vaciado de losa de azotea", "inicio": "2026-10-30", "fin": "2026-10-30"},
        {"partida": "Instalaciones empotradas en muros", "inicio": "2026-10-31", "fin": "2026-10-31"},
        {"partida": "Tarrajeo primario interior", "inicio": "2026-10-31", "fin": "2026-10-31"},
        {"partida": "Tarrajeo exterior fino", "inicio": "2026-10-31", "fin": "2026-10-31"},
        {"partida": "Contrapisos", "inicio": "2026-10-31", "fin": "2026-10-31"},
        {"partida": "Instalación de pisos", "inicio": "2026-10-31", "fin": "2026-10-31"}
    ]
    pd.DataFrame(datos).to_excel(ruta, index=False)

def calcular_avance_planificado(df_crono: pd.DataFrame, fecha_corte: str) -> pd.DataFrame:
    corte = pd.to_datetime(fecha_corte)
    df_crono["inicio"] = pd.to_datetime(df_crono["inicio"])
    df_crono["fin"] = pd.to_datetime(df_crono["fin"])
    planificados = []
    for _, row in df_crono.iterrows():
        if corte < row["inicio"]:
            pct = 0.0
        elif corte >= row["fin"]:
            pct = 100.0
        else:
            total_dias = (row["fin"] - row["inicio"]).days
            transcurridos = (corte - row["inicio"]).days
            pct = round((transcurridos / max(total_dias, 1)) * 100, 1)
        planificados.append(pct)
    df_crono["avance_planificado_pct"] = planificados
    return df_crono

def emparejar_partida(nombre_ia: str, lista_oficial: list[str]) -> str:
    coincidencias = difflib.get_close_matches(nombre_ia, lista_oficial, n=1, cutoff=0.4)
    return coincidencias[0] if coincidencias else nombre_ia

def procesar_control_obra(ruta_crono: str, ruta_reporte: str, fecha_corte: str):
    df_crono = calcular_avance_planificado(pd.read_excel(ruta_crono), fecha_corte)
    df_fotos = pd.read_excel(ruta_reporte)
    partidas_oficiales = df_crono["partida"].tolist()
    df_fotos["partida_oficial"] = df_fotos["partida"].apply(lambda x: emparejar_partida(str(x), partidas_oficiales))

    resumen_fotos = df_fotos.groupby("partida_oficial").agg(
        avance_real_pct=("avance_estimado_pct", "max"),
        fotos_registradas=("archivo", "count"),
        fallos_epp=("uso_epp_completo", lambda s: (~s).sum())
    ).reset_index()

    df_comparativo = pd.merge(
        df_crono, resumen_fotos, left_on="partida", right_on="partida_oficial", how="left"
    ).fillna({"avance_real_pct": 0, "fotos_registradas": 0, "fallos_epp": 0})

    df_comparativo["desviacion_pct"] = round(df_comparativo["avance_real_pct"] - df_comparativo["avance_planificado_pct"], 1)

    alertas = []
    for _, r in df_comparativo.iterrows():
        if r["fotos_registradas"] == 0:
            alertas.append(f"SIN EVIDENCIA: La partida '{r['partida']}' no cuenta con registros fotográficos.")
        if r["desviacion_pct"] < -10.0:
            alertas.append(f"ATRASO CRÍTICO ({r['desviacion_pct']}%): '{r['partida']}' por debajo de lo programado.")
        if r["fallos_epp"] > 0:
            alertas.append(f"SEGURIDAD (EPP): Se detectaron {int(r['fallos_epp'])} foto(s) con EPP incompleto en '{r['partida']}'.")
    return df_comparativo, df_fotos, alertas

def exportar_informe_word(df_comp: pd.DataFrame, alertas: list[str], fecha_corte: str, notas_residente: str = "", salida: str = "informe_semanal.docx"):
    doc = Document()
    doc.add_heading("INFORME SEMANAL DE AVANCE FÍSICO Y SEGURIDAD EN OBRA", level=1)
    doc.add_paragraph("Proyecto: Vivienda unifamiliar de 2 niveles en la Urb. Los Álamos - Piura")
    doc.add_paragraph(f"Fecha de corte: {fecha_corte} | Validado por el Ingeniero Residente")

    doc.add_heading("1. Resumen Ejecutivo", level=2)
    doc.add_paragraph(
        f"A la fecha de corte ({fecha_corte}), el avance físico acumulado promedio del proyecto alcanza "
        f"un {round(df_comp['avance_real_pct'].mean(), 1)}% frente al {round(df_comp['avance_planificado_pct'].mean(), 1)}% programado."
    )
    if notas_residente.strip():
        doc.add_paragraph(f"Observación adicional del Residente: {notas_residente}")

    doc.add_heading("2. Cuadro Comparativo: Planificado vs. Ejecutado", level=2)
    tabla = doc.add_table(rows=1, cols=5)
    tabla.style = "Table Grid"
    for i, h in enumerate(["Partida", "Planificado (%)", "Real (%)", "Desviación (%)", "Fallos EPP"]):
        tabla.rows[0].cells[i].text = h
    for _, row in df_comp.iterrows():
        c = tabla.add_row().cells
        c[0].text, c[1].text, c[2].text, c[3].text, c[4].text = (
            str(row["partida"]),
            f"{row['avance_planificado_pct']}%",
            f"{row['avance_real_pct']}%",
            f"{row['desviacion_pct']}%",
            str(int(row["fallos_epp"]))
        )

    doc.add_heading("3. Alertas y Acciones Correctivas", level=2)
    for a in (alertas or ["No se registraron desviaciones críticas ni incumplimientos de EPP."]):
        doc.add_paragraph(a, style="List Bullet")
    doc.save(salida)

crear_cronograma_ejemplo()
print("✅ Módulo 'obraia_parte2.py' y 'cronograma.xlsx' adaptados y creados con las 30 partidas.")
