import os, json, time, base64, pathlib, argparse
import pandas as pd
from pydantic import BaseModel, Field
import anthropic

class ReporteFoto(BaseModel):
    partida: str
    avance_estimado_pct: int = Field(ge=0, le=100)
    uso_epp_completo: bool
    riesgos: list[str] = Field(default_factory=list)
    observaciones: str

PROMPT_INGENIERO = """Eres ingeniero residente de obra en 'Residencial Los Álamos' (Piura, Perú).
Analiza la foto considerando estas partidas del Nivel 1 y 2:
- Terreno baldío y habilitación inicial
- Limpieza del terreno
- Excavación de zanjas
- Compactación de fondo
- Solado de concreto simple
- Encofrado de sobrecimientos
- Vaciado de sobrecimientos
- Impermeabilización y primera hilada
- Mechas de anclaje
- Encofrado de columnas
- Vaciado de columnas
- Desencofrado de columnas
- Encofrado de losa primer nivel
- Colocación de ladrillos de techo
- Acero estructural de losa
- Instalaciones empotradas en losa
- Acero de temperatura
- Vaciado de losa primer nivel
- Curado de losa
- Replanteo segundo nivel
- Muros portantes segundo nivel
- Columnas y parapetos segundo nivel
- Encofrado de techo final
- Acero e instalaciones de azotea
- Vaciado de losa de azotea
- Instalaciones empotradas en muros
- Tarrajeo primario interior
- Tarrajeo exterior fino
- Contrapisos
- Instalación de pisos

Responde ÚNICAMENTE con JSON válido con las claves:
{"partida": "string", "avance_estimado_pct": int, "uso_epp_completo": bool, "riesgos": ["string"], "observaciones": "string"}"""

def analizar_foto_con_reintentos(client, ruta: pathlib.Path, max_reintentos: int = 3) -> ReporteFoto:
    img_b64 = base64.standard_b64encode(ruta.read_bytes()).decode("utf-8")
    for intento in range(1, max_reintentos + 1):
        try:
            respuesta = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=800,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": img_b64}},
                        {"type": "text", "text": PROMPT_INGENIERO}
                    ]
                }]
            )
            texto = respuesta.content[0].text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return ReporteFoto(**json.loads(texto))
        except Exception as e:
            if intento < max_reintentos:
                time.sleep(2 * intento)
            else:
                raise

def generar_datos_simulados(carpeta: str = "/content/FOTOS") -> list[dict]:
    partidas_lista = [
        ("Terreno baldío y habilitación inicial", "Terreno natural limpio y vacío, cerco provisional de obra perimetral, cartel oficial de obra, caseta de guardianía temporal, señalización de seguridad, lote urbano entre medianeras, vista frontal diurna."),
        ("Limpieza del terreno", "Operarios retirando maleza, basura y desmonte superficial, rastrillos y carretillas en uso, terreno parcialmente nivelado, materiales retirados a zona autorizada."),
        ("Excavación de zanjas", "Zanjas para cimientos corridos y zapatas con cortes definidos y paredes verticales, material excavado apilado a distancia segura, obreros excavando manualmente."),
        ("Compactación de fondo", "Operarios compactando fondo de zanjas con pisones manuales, verificación de cotas mediante nivel de ingeniero, fondo uniforme."),
        ("Solado de concreto simple", "Vaciado de concreto simple f’c=100 kg/cm² en fondo de cimentaciones, superficie homogénea y nivelada, cuadrilla distribuyendo concreto."),
        ("Encofrado de sobrecimientos", "Encofrados de madera alineados, aceitados y apuntalados mediante tornapuntas, control geométrico por capataz."),
        ("Vaciado de sobrecimientos", "Concreto siendo colocado en sobrecimientos, operarios usando reglas vibradoras y herramientas de compactación."),
        ("Impermeabilización y primera hilada", "Sobrecimientos impermeabilizados con pintura asfáltica, colocación de la primera hilada mediante escantillón."),
        ("Mechas de anclaje", "Detalle constructivo de mechas de acero cada 3 hiladas, control de verticalidad con plomada metálica."),
        ("Encofrado de columnas", "Encofrados abrazando endentados, ventanas de inspección visibles, puntales metálicos regulables."),
        ("Vaciado de columnas", "Concreto f’c=210 kg/cm² siendo vaciado en columnas de confinamiento mediante vibrador de aguja."),
        ("Desencofrado de columnas", "Columnas terminadas sin cangrejeras, inicio de curado húmedo con agua y mangueras."),
        ("Encofrado de losa primer nivel", "Sistema completo de encofrado de losa aligerada, vigas y pies derechos apoyados correctamente."),
        ("Colocación de ladrillos de techo", "Ladrillos huecos de arcilla 30x30x15 cm dispuestos entre viguetas de la losa."),
        ("Acero estructural de losa", "Armaduras de vigas, acero positivo, bastones y refuerzo correctamente amarrados."),
        ("Instalaciones empotradas en losa", "Tuberías eléctricas PVC-SAP, cajas octogonales y pases sanitarios antes del vaciado."),
        ("Acero de temperatura", "Malla de temperatura instalada sobre ladrillos de techo, revisión técnica previa al concreto."),
        ("Vaciado de losa primer nivel", "Colocación de concreto en losa aligerada, vigas y escalera, vibrado y regleado uniforme."),
        ("Curado de losa", "Losa del primer nivel con arroceras de agua para curado continuo, superficie completamente húmeda."),
        ("Replanteo segundo nivel", "Marcación de ejes y primera hilada sobre losa curada del segundo nivel."),
        ("Muros portantes segundo nivel", "Levantamiento de muros con ladrillo King Kong, andamios normativos con barandas y acceso seguro."),
        ("Columnas y parapetos segundo nivel", "Encofrado y vaciado de columnas de confinamiento y columnetas de parapetos."),
        ("Encofrado de techo final", "Sistema de encofrado de azotea con vigas soleras, losa aligerada y voladizo frontal."),
        ("Acero e instalaciones de azotea", "Ladrillos de techo, acero estructural, acero de temperatura y canalizaciones eléctricas instaladas."),
        ("Vaciado de losa de azotea", "Concreto fresco en losa aligerada de techo y parapetos perimetrales de seguridad."),
        ("Instalaciones empotradas en muros", "Picado técnico de muros para tuberías de agua y electricidad sin intervenir elementos estructurales."),
        ("Tarrajeo primario interior", "Muros interiores y cielorrasos con mortero rayado, maestras perfectamente aplomadas."),
        ("Tarrajeo exterior fino", "Fachada exterior en proceso de acabado fino, andamios certificados y personal asegurado."),
        ("Contrapisos", "Ejecución de contrapisos frotachados en ambos niveles, superficies listas para revestimientos."),
        ("Instalación de pisos", "Colocación de porcelanato y cerámicos con crucetas niveladoras y adhesivo flexible.")
    ]

    fotos_existentes = sorted(pathlib.Path(carpeta).glob("*.jpg"))
    if not fotos_existentes:
        fotos_nombres = [f"FOTO {i}.jpg" for i in range(1, 31)]
    else:
        fotos_nombres = [f.name for f in fotos_existentes]

    filas = []
    for i, nombre in enumerate(fotos_nombres):
        idx_partida = i % len(partidas_lista)
        partida, obs = partidas_lista[idx_partida]

        # Simular algunos avances y temas de EPP de forma lógica
        avance = min(5 + (i * 3) + (i % 3) * 2, 100)
        epp = (i % 9 != 0) # La mayoría tiene EPP
        riesgos = "Ninguno" if epp else "Falta de uso de casco y chaleco reflectivo en la zona de trabajo"

        filas.append({
            "archivo": nombre,
            "partida": partida,
            "avance_estimado_pct": avance,
            "uso_epp_completo": epp,
            "riesgos": riesgos,
            "observaciones": obs,
            "estado_revision": "OK"
        })
    return filas

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--carpeta", default="/content/FOTOS")
    parser.add_argument("--simulado", action="store_true")
    args = parser.parse_args()

    filas = []
    if args.simulado:
        filas = generar_datos_simulados(args.carpeta)
    else:
        client = anthropic.Anthropic()
        for foto in sorted(pathlib.Path(args.carpeta).glob("*.jpg")):
            try:
                d = analizar_foto_con_reintentos(client, foto).model_dump()
                d["archivo"] = foto.name
                d["riesgos"] = "; ".join(d["riesgos"]) if d["riesgos"] else "Ninguno"
                d["estado_revision"] = "OK"
                filas.append(d)
            except Exception as e:
                filas.append({
                    "archivo": foto.name,
                    "partida": "REVISION_MANUAL",
                    "avance_estimado_pct": 0,
                    "uso_epp_completo": False,
                    "riesgos": str(e),
                    "observaciones": "Revisión manual",
                    "estado_revision": "FALLO"
                })

    pd.DataFrame(filas).to_excel("reporte_avance.xlsx", index=False)
    print(f"✅ Archivo 'reporte_avance.xlsx' generado con éxito con {len(filas)} filas.")

if __name__ == "__main__":
    main()
