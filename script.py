from pathlib import Path
import csv
from datetime import datetime
import locale
from collections import Counter
import json

base = Path('actividad_2.csv')
locale.setlocale(locale.LC_TIME, "es_ES.UTF-8")

try:
    with base.open('r', newline='', encoding="utf-8") as f:
        timestamps = []
        campeones = []
        actividades = []
        entrenadores = []
        reader = csv.DictReader(f)
        for linea in reader:
            timestamps.append(linea['timestamp'])
            campeones.append(linea['campeon'])
            actividades.append(linea['actividad'])
            entrenadores.append(linea['entrenador'])

        # 1 y 2 leer archivo y dias de la semana
        dias_semana = []
        fechas_datetime = []
        for ts in timestamps:
            fecha = datetime.strptime(ts, '%Y-%m-%d %H:%M')
            fechas_datetime.append(fecha)
            dia = fecha.strftime("%A")
            dias_semana.append(dia)

        # 3 dia con mas sesiones de entrenamiento
        contador_dias = Counter(dias_semana)
        max_sesiones = max(contador_dias.values())
        dias_con_mas_sesiones = [dia for dia, count in contador_dias.items() if count == max_sesiones]
        print("\n3. Día/s con más sesiones de entrenamiento:")
        print(f"   {', '.join(dias_con_mas_sesiones)} con {max_sesiones} sesiones")

        # 4 dias entre primer y ultimo entrenamiento
        primer_entrenamiento = min(fechas_datetime)
        ultimo_entrenamiento = max(fechas_datetime)
        dias_transcurridos = (ultimo_entrenamiento - primer_entrenamiento).days
        print(f"\n4. Días entre primer y último entrenamiento: {dias_transcurridos} días")

        # 5 campeon que mas entreno
        contador_campeones = Counter(campeones)
        campeon_mas_entreno = contador_campeones.most_common(1)[0]
        print(f"\n5. Campeón que más entrenó: {campeon_mas_entreno[0]} con {campeon_mas_entreno[1]} entrenamientos")

        # 6 promedio de entrenamientos por cada dia de la semana
        print("\n6. Promedio de entrenamientos por día de la semana:")
        dias_unicos = list(set([fecha.date() for fecha in fechas_datetime]))
        total_dias = len(dias_unicos)
        semanas_totales = total_dias / 7
        for dia, count in sorted(contador_dias.items()):
            promedio = count / semanas_totales
            print(f"   {dia}: {count} entrenamientos (promedio: {promedio:.2f} por semana)")

        # 7 campeon que mas entrena los fines de semana
        entrenamientos_finde = {}
        for i, dia in enumerate(dias_semana):
            if dia in ['sábado', 'domingo']:
                campeon = campeones[i]
                entrenamientos_finde[campeon] = entrenamientos_finde.get(campeon, 0) + 1

        if entrenamientos_finde:
            campeon_finde = max(entrenamientos_finde.items(), key=lambda x: x[1])
            print(
                f"\n7. Campeón que más entrena los fines de semana: {campeon_finde[0]} con {campeon_finde[1]} entrenamientos")
        else:
            print("\n7. No hay entrenamientos en fines de semana")

        # 8 crea carpeta salida y archivo CSV con entrenamientos por campeon
        carpeta_salida = Path('salida')
        carpeta_salida.mkdir(exist_ok=True)

        archivo_csv = carpeta_salida / 'entrenamientos_por_campeon.csv'
        with archivo_csv.open('w', newline='', encoding='utf-8') as f_csv:
            writer = csv.writer(f_csv)
            writer.writerow(['Campeón', 'Cantidad de Entrenamientos'])
            for campeon, cantidad in sorted(contador_campeones.items()):
                writer.writerow([campeon, cantidad])
        print(f"\n8. Archivo CSV creado en: {archivo_csv}")

        # 9 genera archivo JSON con total de registros y entrenamientos por dia
        entrenamientos_por_dia = {}
        for i, dia in enumerate(dias_semana):
            if dia not in entrenamientos_por_dia:
                entrenamientos_por_dia[dia] = {}
            campeon = campeones[i]
            if campeon not in entrenamientos_por_dia[dia]:
                entrenamientos_por_dia[dia][campeon] = 0
            entrenamientos_por_dia[dia][campeon] += 1

        datos_json = {
            "total_registros": len(timestamps),
            "entrenamientos_por_dia": entrenamientos_por_dia
        }

        archivo_json = carpeta_salida / 'entrenamientos_por_dia.json'
        with archivo_json.open('w', encoding='utf-8') as f_json:
            json.dump(datos_json, f_json, ensure_ascii=False, indent=2)
        print(f"9. Archivo JSON creado en: {archivo_json}")

except FileNotFoundError as e:
    print("No se encontró el archivo:", e)
