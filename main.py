import json
from lexico import AnalizadorLexico, TipoToken
from sintactico import AnalizadorSintactico, NodoDeclaracionFuncion
from semantico import AnalizadorSemantico
from optimizador import CodigoTresDirecciones, optimizar_codigo
from generador_mips import GeneradorMIPS

# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

def compilar_pseudoc(codigo_fuente: str):
    print("=" * 60)
    print("COMPILADOR PSEUDO-C")
    print("=" * 60)
    
    # 1. Análisis léxico
    print("\n1. ANÁLISIS LÉXICO")
    print("-" * 40)
    lexer = AnalizadorLexico(codigo_fuente)
    tokens = lexer.tokenizar()
    for token in tokens:
        if token.tipo != TipoToken.EOF:
            print(f"  {token.tipo.value}: '{token.valor}' (línea {token.linea})")
    
    # 2. Análisis sintáctico
    print("\n2. ANÁLISIS SINTÁCTICO (AST)")
    print("-" * 40)
    parser = AnalizadorSintactico(tokens)
    ast = parser.analizar()
    
    # Mostrar AST en formato JSON
    ast_dict = ast.a_dict()
    print("=== AST ===")
    print(json.dumps(ast_dict, indent=2, ensure_ascii=False))
    
    # 3. Análisis semántico e interpretación
    print("\n3. ANÁLISIS SEMÁNTICO Y EJECUCIÓN")
    print("-" * 40)
    semantico = AnalizadorSemantico(ast)
    ambito_main = semantico.interpretar()
    
    if semantico.errores:
        print("  ERRORES SEMÁNTICOS:")
        for error in semantico.errores:
            print(f"    - {error}")
    else:
        print("  Análisis semántico exitoso")
        print("  Tabla de símbolos final:")
        # Mostrar ámbito global (funciones)
        print("    Ámbito global (funciones):")
        for nombre, valor in semantico.tabla.ambitos[0].items():
            if isinstance(valor, NodoDeclaracionFuncion):
                print(f"      {nombre} (función)")
        # Mostrar ámbito del main
        print("    Ámbito main (variables locales):")
        for nombre, valor in ambito_main.items():
            print(f"      {nombre} = {valor}")
    
    # Salir del ámbito del main (ya lo mostramos)
    semantico.tabla.salir_ambito()
    
    # 4. Optimización
    print("\n4. OPTIMIZACIÓN (Código 3 Direcciones)")
    print("-" * 40)
    tac = CodigoTresDirecciones()
    for sentencia in ast.cuerpo:
        tac.generar(sentencia)
    
    print("  Código 3 direcciones SIN optimizar:")
    for linea in tac.codigo:
        print(f"    {linea}")
    
    codigo_optimizado = optimizar_codigo(tac.codigo)
    print("\n  Código OPTIMIZADO:")
    for linea in codigo_optimizado:
        print(f"    {linea}")
    
    # 5. Generación de ensamblador
    print("\n5. CÓDIGO ENSAMBLADOR MIPS")
    print("-" * 40)
    mips = GeneradorMIPS()
    codigo_mips = mips.generar(ast)
    print(codigo_mips)


# ============================================================
# PROGRAMA DE EJEMPLO
# ============================================================

if __name__ == "__main__":
    # Programa original en Pseudo-C
    programa_ejemplo = """
inicio
    a = 10
    b = 20
    c = a + b * 2
    si (c > 30) entonces
        escribir(c)
        d = c - 10
    finsi
    escribir(d)
fin
"""
    
    compilar_pseudoc(programa_ejemplo)
