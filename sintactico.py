from dataclasses import dataclass
from typing import List, Dict, Optional, Any
from lexico import Token, TipoToken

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
# NODOS EXTENDIDOS PARA PSEUDO-C++ CON BLOQUES Y TIPOS
# ============================================================

@dataclass
class NodoDeclaracionConTipo(NodoAST):
    tipo: str  # 'int', 'float', 'void'
    nombre: str
    valor: Optional[NodoAST] = None
    
    def a_dict(self) -> dict:
        return {
            "tipo": "declaracion",
            "tipo_dato": self.tipo,
            "nombre": self.nombre,
            "valor": self.valor.a_dict() if self.valor else None
        }

@dataclass
class NodoBloque(NodoAST):
    instrucciones: List[NodoAST]
    
    def a_dict(self) -> dict:
        return {
            "tipo": "bloque",
            "instrucciones": [inst.a_dict() for inst in self.instrucciones]
        }

@dataclass
class NodoFuncion(NodoAST):
    tipo_retorno: str  # 'int', 'float', 'void'
    nombre: str
    parametros: List[tuple]  # [(tipo, nombre), ...]
    cuerpo: NodoBloque
    
    def a_dict(self) -> dict:
        return {
            "tipo": "funcion",
            "tipo_retorno": self.tipo_retorno,
            "nombre": self.nombre,
            "parametros": self.parametros,
            "cuerpo": self.cuerpo.a_dict()
        }