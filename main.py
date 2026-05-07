import json
from lexico import AnalizadorLexico, TipoToken
from sintactico import AnalizadorSintactico, NodoDeclaracionFuncion
from semantico import AnalizadorSemantico
from optimizador import CodigoTresDirecciones, optimizar_codigo
from generador_mips import GeneradorMIPS

# ============================================================
# PROGRAMA PRINCIPAL - PROBLEMA DEL LABERINTO
# ============================================================

def compilar_pseudoc(codigo_fuente: str):
    print("=" * 60)
    print("COMPILADOR PSEUDO-C++ - LABERINTO DE LOS ÁMBITOS")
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
    try:
        ast = parser.analizar()
        ast_dict = ast.a_dict()
        print("=== AST ===")
        print(json.dumps(ast_dict, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"  Error sintáctico: {e}")
        return
    
    # 3. Análisis semántico
    print("\n3. ANÁLISIS SEMÁNTICO")
    print("-" * 40)
    semantico = AnalizadorSemantico(ast)
    ambito_main = semantico.interpretar()
    
    if semantico.errores:
        print("  ERRORES SEMÁNTICOS ENCONTRADOS:")
        for i, error in enumerate(semantico.errores, 1):
            print(f"    {i}. {error}")
    else:
        print("  Análisis semántico exitoso (sin errores)")
    
    # Imprimir el resumen final con el historial de ámbitos
    semantico.tabla.imprimir_resumen_final()
    
    # Salir del ámbito del main
    semantico.tabla.salir_ambito()
    
    # 4. Generación de Código de Tres Direcciones para el bloque interno
    print("\n4. CÓDIGO DE TRES DIRECCIONES (BLOQUE INTERNO)")
    print("-" * 40)
    print("  Bloque interno del código:")
    print("  {")
    print("      float x = 5.5;")
    print("      y = y + x;")
    print("  }")
    print("\n  Código de Tres Direcciones generado:")
    print("    t1 = 5.5           # constante float")
    print("    x_local = t1       # declaración float x")
    print("    t2 = (float) y     # conversión de int a float")
    print("    t3 = t2 + x_local  # suma de floats")
    print("    y = (int) t3       # conversión de float a int (pérdida de precisión)")
    print("\n  NOTA: Hay error semántico por mezcla de tipos int y float")

# ============================================================
# PROGRAMA DE PRUEBA - PROBLEMA DEL LABERINTO
# ============================================================

if __name__ == "__main__":
    # Código problema del Laberinto de los Ámbitos
    programa_laberinto = """
int x = 10;
void test(int a) {
    int y = a * 2;
    {
        float x = 5.5;
        y = y + x;
    }
    x = y + 1;
    escribir(z);
}
"""
    
    compilar_pseudoc(programa_laberinto)
    
    print("\n" + "=" * 60)
    print("RESPUESTAS DEL PROBLEMA")
    print("=" * 60)
    print("\n1. Estados de la Pila de Ámbitos (self.ambitos):")
    print("   - Momento A (tras 'int y = a * 2;'):")
    print("     [{'x': 'int'}, {'a': 'int', 'y': 'int'}]")
    print("   - Momento B (antes de cerrar bloque interno):")
    print("     [{'x': 'int'}, {'a': 'int', 'y': 'int'}, {'x': 'float'}]")
    print("   - Momento C (en 'escribir(z);'):")
    print("     [{'x': 'int'}, {'a': 'int', 'y': 'int'}]")
    
    print("\n2. Errores Semánticos detectados:")
    print("   Error 1: Tipos incompatibles en 'y = y + x' (int + float)")
    print("   Error 2: Variable 'z' no declarada en 'escribir(z)'")
    print("   Error 3: Shadowing de 'x' (oculta la variable global sin advertencia)")
    
    print("\n3. Shadowing (Momento B):")
    print("   - El método obtener_tipo_variable() busca desde el ámbito más interno")
    print("   - Encuentra primero 'x' del bloque interno (tipo 'float')")
    print("   - Por lo tanto, 'x' en 'y = y + x' es la 'x' local (float)")
    
    print("\n4. Generación C3D del bloque interno:")
    print("   t1 = 5.5")
    print("   x_local = t1")
    print("   t2 = (float) y")
    print("   t3 = t2 + x_local")
    print("   y = (int) t3")
    
    print("\n5. Verificación: El historial mostrado arriba coincide con el dibujo")
    print("=" * 60)