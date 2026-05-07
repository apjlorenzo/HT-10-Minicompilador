from typing import List, Dict, Optional, Any
from sintactico import (NodoAST, NodoPrograma, NodoAsignacion, NodoVariable,
                        NodoNumero, NodoOperacionBinaria, NodoEscribir, NodoSi,
                        NodoLlamada, NodoDeclaracionFuncion, NodoRetorno)

# ============================================================
# 3. ANÁLISIS SEMÁNTICO E INTERPRETACIÓN CON TIPOS
# ============================================================

class TablaSimbolos:
    def __init__(self):
        self.ambitos: List[Dict[str, Any]] = [{}]  # Pila de ámbitos
        self.historial: List[tuple] = []  # Historial de momentos
    
    def guardar_historial(self, momento: str):
        """Guarda una copia del estado actual de la pila de ámbitos"""
        copia = [dict(ambito) for ambito in self.ambitos]
        self.historial.append((momento, copia))
    
    def entrar_ambito(self):
        self.ambitos.append({})
        self.guardar_historial("entrar_ambito")
    
    def salir_ambito(self):
        self.ambitos.pop()
        self.guardar_historial("salir_ambito")
    
    def declarar(self, nombre: str, tipo: str, valor: Any = None):
        """Declara una variable con su tipo"""
        self.ambitos[-1][nombre] = {"tipo": tipo, "valor": valor}
        self.guardar_historial(f"declarar {nombre}:{tipo}")
    
    def obtener_tipo_variable(self, nombre: str) -> Optional[str]:
        """Busca el tipo de una variable desde el ámbito más interno hacia afuera"""
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                return ambito[nombre]["tipo"]
        return None
    
    def obtener_valor(self, nombre: str) -> Optional[Any]:
        """Busca el valor de una variable"""
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                return ambito[nombre]["valor"]
        return None
    
    def asignar(self, nombre: str, valor: Any):
        """Asigna un valor a una variable existente"""
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                tipo = ambito[nombre]["tipo"]
                ambito[nombre]["valor"] = valor
                return
        raise Exception(f"Variable {nombre} no declarada")
    
    def buscar(self, nombre: str) -> Optional[Any]:
        """Busca el valor de una variable (compatibilidad con código existente)"""
        return self.obtener_valor(nombre)
    
    def imprimir_resumen_final(self):
        """Imprime el historial de ámbitos en los momentos clave"""
        print("\n" + "="*60)
        print("HISTORIAL DE ÁMBITOS (Pila self.ambitos)")
        print("="*60)
        for i, (momento, ambitos) in enumerate(self.historial):
            print(f"\n{i+1}. {momento}:")
            for j, ambito in enumerate(ambitos):
                indent = "   " * (j + 1)
                if j == 0:
                    print(f"{indent}Ámbito Global: {ambito}")
                elif j == 1:
                    print(f"{indent}Ámbito función test: {ambito}")
                else:
                    print(f"{indent}Ámbito bloque interno: {ambito}")
        print("="*60)

class AnalizadorSemantico:
    def __init__(self, ast: NodoPrograma):
        self.ast = ast
        self.tabla = TablaSimbolos()
        self.errores = []
    
    def verificar_tipos_compatibles(self, tipo1: str, tipo2: str, operacion: str = "operación") -> bool:
        """Verifica si dos tipos son compatibles para una operación"""
        if tipo1 == tipo2:
            return True
        # En Pseudo-C++ no hay coerción automática
        self.errores.append(f"Error de tipos en {operacion}: no se puede mezclar {tipo1} y {tipo2}")
        return False
    
    def interpretar(self) -> Dict[str, Any]:
        """Ejecuta el programa y retorna el ámbito del main"""
        # Declarar funciones globales
        for nombre_func, nodo_func in self.ast.funciones.items():
            self.tabla.declarar(nombre_func, "funcion", nodo_func)
        
        # Interpretar programa principal
        self.tabla.entrar_ambito()
        for sentencia in self.ast.cuerpo:
            self.visitar(sentencia)
        return self.tabla.ambitos[-1].copy()
    
    def visitar(self, nodo: NodoAST):
        if isinstance(nodo, NodoAsignacion):
            # Verificar que la variable existe
            tipo_var = self.tabla.obtener_tipo_variable(nodo.variable)
            if tipo_var is None:
                self.errores.append(f"Error: Variable {nodo.variable} no declarada")
                return None
            
            valor = self.visitar(nodo.valor)
            tipo_valor = self.obtener_tipo_expresion(nodo.valor)
            
            # Verificar compatibilidad de tipos
            if tipo_var != tipo_valor:
                self.errores.append(f"Error de tipos: no se puede asignar {tipo_valor} a variable {tipo_var}")
            
            self.tabla.asignar(nodo.variable, valor)
            return valor
        
        elif isinstance(nodo, NodoVariable):
            valor = self.tabla.buscar(nodo.nombre)
            if valor is None:
                self.errores.append(f"Variable {nodo.nombre} no definida")
                return 0
            return valor
        
        elif isinstance(nodo, NodoNumero):
            return nodo.valor
        
        elif isinstance(nodo, NodoOperacionBinaria):
            izquierda_val = self.visitar(nodo.izquierda)
            derecha_val = self.visitar(nodo.derecha)
            
            tipo_izq = self.obtener_tipo_expresion(nodo.izquierda)
            tipo_der = self.obtener_tipo_expresion(nodo.derecha)
            
            # Verificar compatibilidad de tipos en la operación
            if tipo_izq != tipo_der:
                self.errores.append(f"Error de tipos en operación {nodo.operador}: {tipo_izq} y {tipo_der} no son compatibles")
                return 0
            
            if nodo.operador == '+':
                return izquierda_val + derecha_val
            elif nodo.operador == '-':
                return izquierda_val - derecha_val
            elif nodo.operador == '*':
                return izquierda_val * derecha_val
            elif nodo.operador == '/':
                if derecha_val == 0:
                    self.errores.append("División por cero")
                    return 0
                return izquierda_val // derecha_val
        
        elif isinstance(nodo, NodoEscribir):
            valor = self.visitar(nodo.valor)
            tipo = self.obtener_tipo_expresion(nodo.valor)
            print(f"[ESCRIBIR] {valor} (tipo: {tipo})")
            return valor
        
        elif isinstance(nodo, NodoSi):
            condicion = self.visitar(nodo.condicion)
            if condicion:
                for sentencia in nodo.cuerpo_entonces:
                    self.visitar(sentencia)
            return None
        
        return None
    
    def obtener_tipo_expresion(self, nodo: NodoAST) -> str:
        """Obtiene el tipo de una expresión"""
        if isinstance(nodo, NodoNumero):
            return "int"
        elif isinstance(nodo, NodoVariable):
            tipo = self.tabla.obtener_tipo_variable(nodo.nombre)
            return tipo if tipo else "desconocido"
        elif isinstance(nodo, NodoOperacionBinaria):
            tipo_izq = self.obtener_tipo_expresion(nodo.izquierda)
            tipo_der = self.obtener_tipo_expresion(nodo.derecha)
            if tipo_izq == tipo_der:
                return tipo_izq
            return "error"
        return "desconocido"