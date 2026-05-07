from typing import List, Dict, Optional, Any
from sintactico import (NodoAST, NodoPrograma, NodoAsignacion, NodoVariable,
                        NodoNumero, NodoOperacionBinaria, NodoEscribir, NodoSi,
                        NodoLlamada, NodoDeclaracionFuncion, NodoRetorno)

# ============================================================
# 3. ANÁLISIS SEMÁNTICO E INTERPRETACIÓN
# ============================================================

class TablaSimbolos:
    def __init__(self):
        self.simbolos: Dict[str, Any] = {}
        self.ambitos: List[Dict[str, Any]] = [{}]
    
    def entrar_ambito(self):
        self.ambitos.append({})
    
    def salir_ambito(self):
        self.ambitos.pop()
    
    def declarar(self, nombre: str, valor: Any = None):
        self.ambitos[-1][nombre] = valor
    
    def buscar(self, nombre: str) -> Optional[Any]:
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                return ambito[nombre]
        return None
    
    def asignar(self, nombre: str, valor: Any):
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                ambito[nombre] = valor
                return
        raise Exception(f"Variable {nombre} no declarada")

class AnalizadorSemantico:
    def __init__(self, ast: NodoPrograma):
        self.ast = ast
        self.tabla = TablaSimbolos()
        self.errores = []
    
    def interpretar(self) -> Dict[str, Any]:
        """Ejecuta el programa y retorna el ámbito del main (con sus variables)"""
        # Declarar funciones globales
        for nombre_func, nodo_func in self.ast.funciones.items():
            self.tabla.declarar(nombre_func, nodo_func)
        
        # Interpretar programa principal
        self.tabla.entrar_ambito()
        for sentencia in self.ast.cuerpo:
            self.visitar(sentencia)
        # Devolvemos una copia del ámbito del main para mostrarlo después
        return self.tabla.ambitos[-1].copy()
    
    def visitar(self, nodo: NodoAST):
        if isinstance(nodo, NodoAsignacion):
            # La variable se declara automáticamente si no existe
            if self.tabla.buscar(nodo.variable) is None:
                self.tabla.declarar(nodo.variable)
            valor = self.visitar(nodo.valor)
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
            elif nodo.operador == '>':
                return izquierda_val > derecha_val
            elif nodo.operador == '<':
                return izquierda_val < derecha_val
            elif nodo.operador == '>=':
                return izquierda_val >= derecha_val
            elif nodo.operador == '<=':
                return izquierda_val <= derecha_val
            elif nodo.operador == '==':
                return izquierda_val == derecha_val
        
        elif isinstance(nodo, NodoEscribir):
            valor = self.visitar(nodo.valor)
            print(f"[ESCRIBIR] {valor}")
            return valor
        
        elif isinstance(nodo, NodoSi):
            condicion = self.visitar(nodo.condicion)
            if condicion:
                for sentencia in nodo.cuerpo_entonces:
                    self.visitar(sentencia)
            return None
        
        elif isinstance(nodo, NodoLlamada):
            funcion = self.tabla.buscar(nodo.nombre)
            if funcion is None:
                self.errores.append(f"Función {nodo.nombre} no definida")
                return 0
            
            if len(nodo.argumentos) != len(funcion.parametros):
                self.errores.append(f"Función {nodo.nombre}: esperaba {len(funcion.parametros)} argumentos, recibió {len(nodo.argumentos)}")
                return 0
            
            # Evaluar argumentos
            valores_args = [self.visitar(arg) for arg in nodo.argumentos]
            
            # Ejecutar función
            self.tabla.entrar_ambito()
            for nombre_param, valor_param in zip(funcion.parametros, valores_args):
                self.tabla.declarar(nombre_param, valor_param)
            
            resultado = self.visitar(funcion.cuerpo)
            self.tabla.salir_ambito()
            return resultado
        
        elif isinstance(nodo, NodoRetorno):
            return self.visitar(nodo.valor)
        
        return None
