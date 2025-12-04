# syllabifier.py
# Motor de reglas para separación silábica (simulación tipo DFA)
# Corregido para seguir las reglas RAE correctamente

from typing import List, Tuple

# --- Configuración del alfabeto ---
VF = set(["a", "e", "o", "á", "é", "ó"])
VD = set(["i", "u", "í", "ú"])
VALL = VF.union(VD)
DIGRAPHS = ["ch", "ll", "rr"]

# Grupos consonánticos irrompibles (consonante + l/r)
IRROMPIBLES = set([
    "pr", "pl", "br", "bl", "tr", "dr", "cr", "cl", "fr", "fl", 
    "gr", "gl", "kr", "kl"
])

ACCENTED = set(["á", "é", "í", "ó", "ú"])

def _is_vowel(ch: str) -> bool:
    return ch.lower() in VALL

def _is_vf(ch: str) -> bool:
    return ch.lower() in VF

def _is_vd(ch: str) -> bool:
    return ch.lower() in VD

def _has_accent(ch: str) -> bool:
    return ch in ACCENTED

def _protect_digraphs(word: str) -> str:
    """Reemplaza dígrafos con placeholders únicos"""
    w = word
    w = w.replace("ch", "Ç")
    w = w.replace("ll", "Ł")
    w = w.replace("rr", "Ŕ")
    return w

def _unprotect(word: str) -> str:
    """Restaura dígrafos desde placeholders"""
    w = word
    w = w.replace("Ç", "ch")
    w = w.replace("Ł", "ll")
    w = w.replace("Ŕ", "rr")
    return w

def _is_irrompible(c1: str, c2: str) -> bool:
    """Verifica si dos consonantes forman un grupo irrompible"""
    pair = (c1 + c2).lower()
    # Desproteger para comparar
    pair = pair.replace("ç", "ch").replace("ł", "ll").replace("ŕ", "rr")
    return pair in IRROMPIBLES

def syllabify(word: str) -> Tuple[str, List[str]]:
    """
    Separa la palabra en sílabas siguiendo las reglas RAE.
    Retorna: (palabra_separada, lista_de_reglas_aplicadas)
    """
    if not word.strip():
        return "", []
    
    original = word
    w = word.strip().lower()
    w = _protect_digraphs(w)
    chars = list(w)
    n = len(chars)
    
    if n == 0:
        return "", []
    
    syllables = []
    rules_applied = []
    i = 0
    
    while i < n:
        syl = ""
        
        # 1. Onset: consonantes iniciales
        while i < n and not _is_vowel(chars[i]):
            syl += chars[i]
            i += 1
        
        if i >= n:
            # Solo consonantes al final, agregar a última sílaba
            if syllables:
                syllables[-1] += syl
            else:
                syllables.append(syl)
            break
        
        # 2. Núcleo: secuencia de vocales
        nucleus_start = i
        vowel_seq = []
        
        while i < n and _is_vowel(chars[i]):
            vowel_seq.append(chars[i])
            i += 1
        
        # Analizar la secuencia vocálica (diptongo/hiato)
        if len(vowel_seq) == 1:
            syl += vowel_seq[0]
        elif len(vowel_seq) == 2:
            v1, v2 = vowel_seq[0], vowel_seq[1]
            
            # Regla: VD acentuada rompe la unión (hiato)
            if _is_vd(v1) and _has_accent(v1):
                syl += v1
                syllables.append(syl)
                rules_applied.append("Hiato (VD acentuada)")
                # La segunda vocal inicia nueva sílaba, retroceder
                i = nucleus_start + 1
                continue
            elif _is_vd(v2) and _has_accent(v2):
                syl += v1
                syllables.append(syl)
                rules_applied.append("Hiato (VD acentuada)")
                i = nucleus_start + 1
                continue
            
            # Regla: VF + VF = hiato
            elif _is_vf(v1) and _is_vf(v2):
                syl += v1
                syllables.append(syl)
                rules_applied.append("Hiato (VF+VF)")
                i = nucleus_start + 1
                continue
            
            # Diptongo: VF+VD, VD+VF, VD+VD
            else:
                syl += v1 + v2
                rules_applied.append("Diptongo")
        
        else:  # 3 o más vocales (triptongo o combinación)
            # Simplificación: tratamos las primeras dos según reglas
            v1, v2 = vowel_seq[0], vowel_seq[1]
            
            if (_is_vd(v1) and _has_accent(v1)) or (_is_vd(v2) and _has_accent(v2)):
                syl += v1
                syllables.append(syl)
                rules_applied.append("Hiato (VD acentuada)")
                i = nucleus_start + 1
                continue
            elif _is_vf(v1) and _is_vf(v2):
                syl += v1
                syllables.append(syl)
                rules_applied.append("Hiato (VF+VF)")
                i = nucleus_start + 1
                continue
            else:
                # Triptongo o diptongo extendido
                syl += "".join(vowel_seq)
                rules_applied.append("Diptongo/Triptongo")
        
        # 3. Coda: consonantes finales
        # Buscar cuántas consonantes hay hasta la próxima vocal
        consonants = []
        j = i
        while j < n and not _is_vowel(chars[j]):
            consonants.append(chars[j])
            j += 1
        
        # Decidir cuántas consonantes van con esta sílaba
        if j >= n:
            # No hay más vocales, todas las consonantes van aquí
            syl += "".join(consonants)
            syllables.append(syl)
            break
        
        # Hay siguiente vocal
        num_cons = len(consonants)
        
        if num_cons == 0:
            # V-V ya manejado arriba
            syllables.append(syl)
        
        elif num_cons == 1:
            # V-C-V: consonante va con la siguiente vocal
            syllables.append(syl)
            rules_applied.append("V-C-V")
            i = j - 1  # Posicionar antes de la consonante
        
        elif num_cons == 2:
            # V-CC-V: verificar si es grupo irrompible
            if _is_irrompible(consonants[0], consonants[1]):
                # Grupo irrompible: ambas van con la siguiente
                syllables.append(syl)
                rules_applied.append("Grupo consonántico irrompible")
                i = j - 2
            else:
                # Separar: primera va aquí, segunda con la siguiente
                syl += consonants[0]
                syllables.append(syl)
                rules_applied.append("V-CC-V (separar)")
                i = j - 1
        
        elif num_cons >= 3:
            # V-CCC-V o más
            # Verificar si las dos últimas forman grupo irrompible
            if _is_irrompible(consonants[-2], consonants[-1]):
                # Las dos últimas van juntas: dividir antes de ellas
                coda = "".join(consonants[:-2])
                syl += coda
                syllables.append(syl)
                rules_applied.append("V-CCC-V (últimas 2 irrompibles)")
                i = j - 2
            else:
                # Primera consonante va aquí, resto con la siguiente
                syl += consonants[0]
                syllables.append(syl)
                rules_applied.append("V-CCC-V (1+resto)")
                i = j - (num_cons - 1)
    
    # Limpiar y desproteger
    out_syllables = [_unprotect(s) for s in syllables if s]
    separated = "-".join(out_syllables)
    
    # Eliminar reglas duplicadas conservando orden
    unique_rules = []
    for r in rules_applied:
        if r not in unique_rules:
            unique_rules.append(r)
    
    return separated, unique_rules