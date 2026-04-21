
import re
import json
from dataclasses import dataclass
from typing import List, Dict, Optional, Any
from enum import Enum

# ============================================================
# 1. ANÁLISIS LÉXICO
# ============================================================

class TipoToken(Enum):
    # Palabras reservadas
    INICIO = "INICIO"
    FIN = "FIN"
    SI = "SI"
    ENTONCES = "ENTONCES"
    FINSI = "FINSI"
    ESCRIBIR = "ESCRIBIR"
    FUNCION = "FUNCION"
    RETORNA = "RETORNA"
    
    # Operadores
    ASIGN = "ASIGN"
    MAS = "MAS"
    MENOS = "MENOS"
    MULT = "MULT"
    DIV = "DIV"
    MAYOR = "MAYOR"
    MENOR = "MENOR"
    MAYORIGUAL = "MAYORIGUAL"
    MENORIGUAL = "MENORIGUAL"
    IGUAL = "IGUAL"
    
    # Otros
    ID = "ID"
    NUMERO = "NUMERO"
    PARIZQ = "PARIZQ"
    PARDER = "PARDER"
    COMA = "COMA"
    EOF = "EOF"

@dataclass
class Token:
    tipo: TipoToken
    valor: Any
    linea: int

class AnalizadorLexico:
    def __init__(self, fuente: str):
        self.fuente = fuente
        self.posicion = 0
        self.linea = 1
        self.tokens = []
        
    def tokenizar(self) -> List[Token]:
        while self.posicion < len(self.fuente):
            if self.omitir_espacios():
                continue
            if self.omitir_comentario():
                continue
                
            token = self.siguiente_token()
            if token:
                self.tokens.append(token)
        
        self.tokens.append(Token(TipoToken.EOF, None, self.linea))
        return self.tokens
    
    def omitir_espacios(self) -> bool:
        if self.fuente[self.posicion].isspace():
            if self.fuente[self.posicion] == '\n':
                self.linea += 1
            self.posicion += 1
            return True
        return False
    
    def omitir_comentario(self) -> bool:
        if self.posicion + 1 < len(self.fuente) and self.fuente[self.posicion:self.posicion+2] == '//':
            while self.posicion < len(self.fuente) and self.fuente[self.posicion] != '\n':
                self.posicion += 1
            return True
        return False
    
    def siguiente_token(self) -> Optional[Token]:
        ch = self.fuente[self.posicion]
        
        # Palabras reservadas e identificadores
        if ch.isalpha() or ch == '_':
            inicio = self.posicion
            while self.posicion < len(self.fuente) and (self.fuente[self.posicion].isalnum() or self.fuente[self.posicion] == '_'):
                self.posicion += 1
            palabra = self.fuente[inicio:self.posicion]
            
            reservadas = {
                'inicio': TipoToken.INICIO,
                'fin': TipoToken.FIN,
                'si': TipoToken.SI,
                'entonces': TipoToken.ENTONCES,
                'finsi': TipoToken.FINSI,
                'escribir': TipoToken.ESCRIBIR,
                'funcion': TipoToken.FUNCION,
                'retorna': TipoToken.RETORNA
            }
            
            if palabra in reservadas:
                return Token(reservadas[palabra], palabra, self.linea)
            return Token(TipoToken.ID, palabra, self.linea)
        
        # Números
        if ch.isdigit():
            inicio = self.posicion
            while self.posicion < len(self.fuente) and self.fuente[self.posicion].isdigit():
                self.posicion += 1
            valor = int(self.fuente[inicio:self.posicion])
            return Token(TipoToken.NUMERO, valor, self.linea)
        
        # Operadores y símbolos
        self.posicion += 1
        
        if ch == '=':
            if self.posicion < len(self.fuente) and self.fuente[self.posicion] == '=':
                self.posicion += 1
                return Token(TipoToken.IGUAL, '==', self.linea)
            return Token(TipoToken.ASIGN, '=', self.linea)
        if ch == '+':
            return Token(TipoToken.MAS, '+', self.linea)
        if ch == '-':
            return Token(TipoToken.MENOS, '-', self.linea)
        if ch == '*':
            return Token(TipoToken.MULT, '*', self.linea)
        if ch == '/':
            return Token(TipoToken.DIV, '/', self.linea)
        if ch == '>':
            if self.posicion < len(self.fuente) and self.fuente[self.posicion] == '=':
                self.posicion += 1
                return Token(TipoToken.MAYORIGUAL, '>=', self.linea)
            return Token(TipoToken.MAYOR, '>', self.linea)
        if ch == '<':
            if self.posicion < len(self.fuente) and self.fuente[self.posicion] == '=':
                self.posicion += 1
                return Token(TipoToken.MENORIGUAL, '<=', self.linea)
            return Token(TipoToken.MENOR, '<', self.linea)
        if ch == '(':
            return Token(TipoToken.PARIZQ, '(', self.linea)
        if ch == ')':
            return Token(TipoToken.PARDER, ')', self.linea)
        if ch == ',':
            return Token(TipoToken.COMA, ',', self.linea)
        
        raise Exception(f"Carácter no reconocido '{ch}' en línea {self.linea}")


# ============================================================
# 2. ANÁLISIS SINTÁCTICO (AST)
# ============================================================

class NodoAST:
    def a_dict(self) -> dict:
        raise NotImplementedError

@dataclass
class NodoNumero(NodoAST):
    valor: int
    
    def a_dict(self) -> dict:
        return {"tipo": "numero", "valor": self.valor}

@dataclass
class NodoVariable(NodoAST):
    nombre: str
    
    def a_dict(self) -> dict:
        return {"tipo": "variable", "nombre": self.nombre}

@dataclass
class NodoOperacionBinaria(NodoAST):
    operador: str
    izquierda: NodoAST
    derecha: NodoAST
    
    def a_dict(self) -> dict:
        return {
            "tipo": "operacion_binaria",
            "operador": self.operador,
            "izquierda": self.izquierda.a_dict(),
            "derecha": self.derecha.a_dict()
        }

@dataclass
class NodoAsignacion(NodoAST):
    variable: str
    valor: NodoAST
    
    def a_dict(self) -> dict:
        return {
            "tipo": "asignacion",
            "variable": self.variable,
            "valor": self.valor.a_dict()
        }

@dataclass
class NodoEscribir(NodoAST):
    valor: NodoAST
    
    def a_dict(self) -> dict:
        return {
            "tipo": "escribir",
            "argumentos": [self.valor.a_dict()]
        }

@dataclass
class NodoSi(NodoAST):
    condicion: NodoAST
    cuerpo_entonces: List[NodoAST]
    
    def a_dict(self) -> dict:
        return {
            "tipo": "condicional",
            "condicion": self.condicion.a_dict(),
            "cuerpo_entonces": [stmt.a_dict() for stmt in self.cuerpo_entonces]
        }

@dataclass
class NodoDeclaracionFuncion(NodoAST):
    nombre: str
    parametros: List[str]
    cuerpo: NodoAST
    
    def a_dict(self) -> dict:
        return {
            "tipo": "funcion",
            "nombre": self.nombre,
            "parametros": self.parametros,
            "cuerpo": self.cuerpo.a_dict()
        }

@dataclass
class NodoRetorno(NodoAST):
    valor: NodoAST
    
    def a_dict(self) -> dict:
        return {
            "tipo": "retorno",
            "valor": self.valor.a_dict()
        }

@dataclass
class NodoLlamada(NodoAST):
    nombre: str
    argumentos: List[NodoAST]
    
    def a_dict(self) -> dict:
        return {
            "tipo": "llamada",
            "funcion": self.nombre,
            "argumentos": [arg.a_dict() for arg in self.argumentos]
        }

@dataclass
class NodoPrograma(NodoAST):
    cuerpo: List[NodoAST]
    funciones: Dict[str, NodoDeclaracionFuncion]
    
    def a_dict(self) -> dict:
        return {
            "programa": "Pseudo-C Program",
            "funciones": [func.a_dict() for func in self.funciones.values()],
            "main": {
                "funcion": "main",
                "parametros": [],
                "cuerpo": [stmt.a_dict() for stmt in self.cuerpo]
            }
        }

class AnalizadorSintactico:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.posicion = 0
        self.funciones = {}
    
    def token_actual(self) -> Token:
        return self.tokens[self.posicion]
    
    def consumir(self, tipo: TipoToken) -> Token:
        if self.token_actual().tipo == tipo:
            token = self.token_actual()
            self.posicion += 1
            return token
        raise Exception(f"Se esperaba {tipo}, encontrado {self.token_actual().tipo}")
    
    def analizar(self) -> NodoPrograma:
        cuerpo = []
        self.consumir(TipoToken.INICIO)
        
        while self.token_actual().tipo != TipoToken.FIN:
            if self.token_actual().tipo == TipoToken.FUNCION:
                func = self.analizar_funcion()
                self.funciones[func.nombre] = func
            else:
                stmt = self.analizar_sentencia()
                cuerpo.append(stmt)
        
        self.consumir(TipoToken.FIN)
        return NodoPrograma(cuerpo, self.funciones)
    
    def analizar_funcion(self) -> NodoDeclaracionFuncion:
        self.consumir(TipoToken.FUNCION)
        token_nombre = self.consumir(TipoToken.ID)
        nombre = token_nombre.valor
        self.consumir(TipoToken.PARIZQ)
        
        parametros = []
        if self.token_actual().tipo == TipoToken.ID:
            parametros.append(self.consumir(TipoToken.ID).valor)
            while self.token_actual().tipo == TipoToken.COMA:
                self.consumir(TipoToken.COMA)
                parametros.append(self.consumir(TipoToken.ID).valor)
        
        self.consumir(TipoToken.PARDER)
        cuerpo = self.analizar_retorno()
        return NodoDeclaracionFuncion(nombre, parametros, cuerpo)
    
    def analizar_retorno(self) -> NodoRetorno:
        self.consumir(TipoToken.RETORNA)
        valor = self.analizar_expresion()
        return NodoRetorno(valor)
    
    def analizar_sentencia(self) -> NodoAST:
        token = self.token_actual()
        
        if token.tipo == TipoToken.ID:
            # Puede ser asignación o llamada a función
            nombre_var = token.valor
            self.posicion += 1
            
            if self.token_actual().tipo == TipoToken.ASIGN:
                self.consumir(TipoToken.ASIGN)
                expr = self.analizar_expresion()
                return NodoAsignacion(nombre_var, expr)
            else:
                # Es una llamada a función
                return self.analizar_llamada_desde_var(nombre_var)
        
        elif token.tipo == TipoToken.ESCRIBIR:
            self.consumir(TipoToken.ESCRIBIR)
            self.consumir(TipoToken.PARIZQ)
            expr = self.analizar_expresion()
            self.consumir(TipoToken.PARDER)
            return NodoEscribir(expr)
        
        elif token.tipo == TipoToken.SI:
            self.consumir(TipoToken.SI)
            self.consumir(TipoToken.PARIZQ)
            condicion = self.analizar_expresion()
            self.consumir(TipoToken.PARDER)
            self.consumir(TipoToken.ENTONCES)
            
            cuerpo_entonces = []
            while self.token_actual().tipo != TipoToken.FINSI:
                cuerpo_entonces.append(self.analizar_sentencia())
            
            self.consumir(TipoToken.FINSI)
            return NodoSi(condicion, cuerpo_entonces)
        
        raise Exception(f"Sentencia no reconocida: {token}")
    
    def analizar_llamada_desde_var(self, nombre_func: str) -> NodoLlamada:
        self.consumir(TipoToken.PARIZQ)
        argumentos = []
        
        if self.token_actual().tipo != TipoToken.PARDER:
            argumentos.append(self.analizar_expresion())
            while self.token_actual().tipo == TipoToken.COMA:
                self.consumir(TipoToken.COMA)
                argumentos.append(self.analizar_expresion())
        
        self.consumir(TipoToken.PARDER)
        return NodoLlamada(nombre_func, argumentos)
    
    def analizar_expresion(self) -> NodoAST:
        return self.analizar_comparacion()
    
    def analizar_comparacion(self) -> NodoAST:
        nodo = self.analizar_suma()
        
        while self.token_actual().tipo in [TipoToken.MAYOR, TipoToken.MENOR, 
                                            TipoToken.MAYORIGUAL, TipoToken.MENORIGUAL,
                                            TipoToken.IGUAL]:
            token_op = self.token_actual()
            self.posicion += 1
            derecha = self.analizar_suma()
            nodo = NodoOperacionBinaria(token_op.valor, nodo, derecha)
        
        return nodo
    
    def analizar_suma(self) -> NodoAST:
        nodo = self.analizar_multiplicacion()
        
        while self.token_actual().tipo in [TipoToken.MAS, TipoToken.MENOS]:
            token_op = self.token_actual()
            self.posicion += 1
            derecha = self.analizar_multiplicacion()
            nodo = NodoOperacionBinaria(token_op.valor, nodo, derecha)
        
        return nodo
    
    def analizar_multiplicacion(self) -> NodoAST:
        nodo = self.analizar_primario()
        
        while self.token_actual().tipo in [TipoToken.MULT, TipoToken.DIV]:
            token_op = self.token_actual()
            self.posicion += 1
            derecha = self.analizar_primario()
            nodo = NodoOperacionBinaria(token_op.valor, nodo, derecha)
        
        return nodo
    
    def analizar_primario(self) -> NodoAST:
        token = self.token_actual()
        
        if token.tipo == TipoToken.NUMERO:
            self.posicion += 1
            return NodoNumero(token.valor)
        
        elif token.tipo == TipoToken.ID:
            # Verificar si es llamada a función
            self.posicion += 1
            if self.token_actual().tipo == TipoToken.PARIZQ:
                self.posicion -= 1  # Retroceder para parsear como llamada
                return self.analizar_llamada()
            return NodoVariable(token.valor)
        
        elif token.tipo == TipoToken.PARIZQ:
            self.consumir(TipoToken.PARIZQ)
            nodo = self.analizar_expresion()
            self.consumir(TipoToken.PARDER)
            return nodo
        
        raise Exception(f"Token inesperado en expresión: {token}")
    
    def analizar_llamada(self) -> NodoLlamada:
        token_nombre = self.consumir(TipoToken.ID)
        self.consumir(TipoToken.PARIZQ)
        
        argumentos = []
        if self.token_actual().tipo != TipoToken.PARDER:
            argumentos.append(self.analizar_expresion())
            while self.token_actual().tipo == TipoToken.COMA:
                self.consumir(TipoToken.COMA)
                argumentos.append(self.analizar_expresion())
        
        self.consumir(TipoToken.PARDER)
        return NodoLlamada(token_nombre.valor, argumentos)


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


# ============================================================
# 5. GENERACIÓN DE CÓDIGO ENSAMBLADOR (MIPS)
# ============================================================

class GeneradorMIPS:
    def __init__(self):
        self.codigo = []
        self.cont_etiqueta = 0
        self.registros_vars = {}
        self.sig_reg = 0
    
    def nueva_etiqueta(self) -> str:
        self.cont_etiqueta += 1
        return f"L{self.cont_etiqueta}"
    
    def obtener_reg(self, var: str) -> str:
        if var not in self.registros_vars:
            self.registros_vars[var] = f"$t{self.sig_reg}"
            self.sig_reg += 1
        return self.registros_vars[var]
    
    def generar(self, ast: NodoPrograma) -> str:
        self.codigo = [
            ".data",
            "newline: .asciiz \"\\n\"",
            ".text",
            ".globl main",
            "main:"
        ]
        
        for sentencia in ast.cuerpo:
            self._gen(sentencia)
        
        self.codigo.append("    li $v0, 10")
        self.codigo.append("    syscall")
        
        # Generar funciones
        for nombre_func, nodo_func in ast.funciones.items():
            self.codigo.append(f"\n{nombre_func}:")
            self._gen_funcion(nodo_func)
        
        return "\n".join(self.codigo)
    
    def _gen(self, nodo: NodoAST):
        if isinstance(nodo, NodoAsignacion):
            reg = self.obtener_reg(nodo.variable)
            self._gen_expresion(nodo.valor, reg)
        
        elif isinstance(nodo, NodoEscribir):
            if isinstance(nodo.valor, NodoVariable):
                reg = self.obtener_reg(nodo.valor.nombre)
                self.codigo.append(f"    move $a0, {reg}")
            else:
                self.codigo.append(f"    li $a0, {self._gen_expresion(nodo.valor)}")
            self.codigo.append("    li $v0, 1")
            self.codigo.append("    syscall")
            self.codigo.append("    li $v0, 4")
            self.codigo.append("    la $a0, newline")
            self.codigo.append("    syscall")
        
        elif isinstance(nodo, NodoSi):
            etiqueta_falsa = self.nueva_etiqueta()
            etiqueta_fin = self.nueva_etiqueta()
            
            reg_cond = self._gen_expresion(nodo.condicion)
            self.codigo.append(f"    beq {reg_cond}, $zero, {etiqueta_falsa}")
            
            for sentencia in nodo.cuerpo_entonces:
                self._gen(sentencia)
            
            self.codigo.append(f"    j {etiqueta_fin}")
            self.codigo.append(f"{etiqueta_falsa}:")
            self.codigo.append(f"{etiqueta_fin}:")
    
    def _gen_expresion(self, nodo: NodoAST, reg_destino: str = None) -> str:
        if isinstance(nodo, NodoNumero):
            if reg_destino:
                self.codigo.append(f"    li {reg_destino}, {nodo.valor}")
                return reg_destino
            return nodo.valor
        
        elif isinstance(nodo, NodoVariable):
            reg = self.obtener_reg(nodo.nombre)
            if reg_destino and reg_destino != reg:
                self.codigo.append(f"    move {reg_destino}, {reg}")
                return reg_destino
            return reg
        
        elif isinstance(nodo, NodoOperacionBinaria):
            if reg_destino is None:
                reg_destino = f"$t{self.sig_reg}"
                self.sig_reg += 1
            
            reg_izq = self._gen_expresion(nodo.izquierda)
            reg_der = self._gen_expresion(nodo.derecha)
            
            if nodo.operador == '+':
                self.codigo.append(f"    add {reg_destino}, {reg_izq}, {reg_der}")
            elif nodo.operador == '-':
                self.codigo.append(f"    sub {reg_destino}, {reg_izq}, {reg_der}")
            elif nodo.operador == '*':
                self.codigo.append(f"    mul {reg_destino}, {reg_izq}, {reg_der}")
            elif nodo.operador == '/':
                self.codigo.append(f"    div {reg_izq}, {reg_der}")
                self.codigo.append(f"    mflo {reg_destino}")
            elif nodo.operador == '>':
                self.codigo.append(f"    slt {reg_destino}, {reg_der}, {reg_izq}")
            
            return reg_destino
    
    def _gen_funcion(self, nodo_func: NodoDeclaracionFuncion):
        # Guardar $ra
        self.codigo.append("    addi $sp, $sp, -4")
        self.codigo.append("    sw $ra, 0($sp)")
        
        # Parámetros ya están en $a0, $a1, etc.
        for i, param in enumerate(nodo_func.parametros):
            self.obtener_reg(param)
            self.codigo.append(f"    move {self.obtener_reg(param)}, $a{i}")
        
        # Generar cuerpo
        self._gen(nodo_func.cuerpo)
        
        # Restaurar $ra y retornar
        self.codigo.append("    lw $ra, 0($sp)")
        self.codigo.append("    addi $sp, $sp, 4")
        self.codigo.append("    jr $ra")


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