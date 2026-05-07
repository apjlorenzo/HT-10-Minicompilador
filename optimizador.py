from typing import List
from sintactico import (NodoAST, NodoNumero, NodoVariable, NodoOperacionBinaria,
                        NodoAsignacion, NodoEscribir, NodoSi)

# ============================================================
# 4. OPTIMIZACIÓN (Código 3 direcciones)
# ============================================================

class CodigoTresDirecciones:
    def __init__(self):
        self.codigo = []
        self.cont_temp = 0
    
    def nueva_temp(self) -> str:
        self.cont_temp += 1
        return f"t{self.cont_temp}"
    
    def agregar(self, op: str, arg1: str, arg2: str = None, resultado: str = None):
        if resultado is None:
            resultado = self.nueva_temp()
        if arg2:
            self.codigo.append(f"{resultado} = {arg1} {op} {arg2}")
        else:
            self.codigo.append(f"{resultado} = {op} {arg1}")
        return resultado
    
    def generar(self, nodo: NodoAST) -> str:
        return self._gen(nodo)
    
    def _gen(self, nodo: NodoAST) -> str:
        if isinstance(nodo, NodoNumero):
            return str(nodo.valor)
        elif isinstance(nodo, NodoVariable):
            return nodo.nombre
        elif isinstance(nodo, NodoOperacionBinaria):
            izquierda = self._gen(nodo.izquierda)
            derecha = self._gen(nodo.derecha)
            return self.agregar(nodo.operador, izquierda, derecha)
        elif isinstance(nodo, NodoAsignacion):
            valor = self._gen(nodo.valor)
            self.codigo.append(f"{nodo.variable} = {valor}")
            return nodo.variable
        elif isinstance(nodo, NodoEscribir):
            valor = self._gen(nodo.valor)
            self.codigo.append(f"escribir {valor}")
            return None
        elif isinstance(nodo, NodoSi):
            cond = self._gen(nodo.condicion)
            etiqueta = f"L{len(self.codigo)}"
            self.codigo.append(f"si_falso {cond} goto {etiqueta}")
            for sentencia in nodo.cuerpo_entonces:
                self._gen(sentencia)
            self.codigo.append(f"{etiqueta}:")
            return None
        return None

def optimizar_codigo(codigo: List[str]) -> List[str]:
    """Aplica optimizaciones al código de 3 direcciones"""
    optimizado = []
    for linea in codigo:
        # Plegado de constantes
        if ' = ' in linea and '+' in linea and not any(c.isalpha() for c in linea.split('=')[1] if c.isalpha()):
            partes = linea.split(' = ')
            if len(partes) == 2:
                expr = partes[1]
                try:
                    resultado = eval(expr)
                    optimizado.append(f"{partes[0]} = {resultado}")
                    continue
                except:
                    pass
        # Eliminación de código muerto (simple)
        if 'goto' in linea or 'si_falso' in linea:
            optimizado.append(linea)
        elif linea not in optimizado:
            optimizado.append(linea)
    return optimizado
