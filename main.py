# main.py
# Script principal que lee palabras_entrada.txt, aplica syllabify y genera tokens_salida.txt
from syllabifier import syllabify
import csv
from pathlib import Path

INPUT_FILE = "palabras_entrada.txt"
OUTPUT_FILE = "tokens_salida.txt"
CSV_OUTPUT = "salida_tabla.csv"

def procesar_archivo(inp=INPUT_FILE, out=OUTPUT_FILE, csv_out=CSV_OUTPUT):
    """
    Lee palabras desde inp, las procesa con syllabify y genera archivos de salida.
    """
    p = Path(inp)
    if not p.exists():
        print(f"ERROR: No se encontró el archivo {inp}")
        print(f"Crea el archivo '{inp}' con una palabra por línea.")
        return

    rows = []
    
    try:
        with p.open(encoding="utf-8") as f:
            palabras = [line.strip() for line in f if line.strip()]
    except Exception as e:
        print(f"ERROR al leer {inp}: {e}")
        return

    if not palabras:
        print(f"ADVERTENCIA: El archivo {inp} está vacío.")
        return

    print(f"\nProcesando {len(palabras)} palabra(s)...\n")
    
    for w in palabras:
        separada, reglas = syllabify(w)
        rows.append({
            "Palabra Original": w,
            "Separación Silábica": separada,
            "Reglas Aplicadas": "; ".join(reglas) if reglas else "-"
        })
        print(f"{w:20} -> {separada}")

    # Escribir tokens_salida.txt (formato tabular legible)
    try:
        with open(out, "w", encoding="utf-8") as f:
            # Encabezados
            f.write(f"{'Palabra Original':<20} {'Separación Silábica':<25} {'Reglas Aplicadas'}\n")
            f.write("-" * 80 + "\n")
            
            # Datos
            for r in rows:
                f.write(f"{r['Palabra Original']:<20} {r['Separación Silábica']:<25} {r['Reglas Aplicadas']}\n")
        
        print(f"\n✓ Generado exitosamente: {out}")
    except Exception as e:
        print(f"ERROR al escribir {out}: {e}")

    # Escribir CSV para tabla
    try:
        with open(csv_out, "w", encoding="utf-8", newline="") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=["Palabra Original", "Separación Silábica", "Reglas Aplicadas"])
            writer.writeheader()
            for r in rows:
                writer.writerow(r)
        
        print(f"✓ Generado exitosamente: {csv_out}")
    except Exception as e:
        print(f"ERROR al escribir {csv_out}: {e}")

    print("\n" + "="*80)
    print("PROCESO COMPLETADO")
    print("="*80)


if __name__ == "__main__":
    procesar_archivo()