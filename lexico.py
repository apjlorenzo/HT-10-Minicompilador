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
    INT = "INT"
    FLOAT = "FLOAT"
    VOID = "VOID"
    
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
    NUMERO_FLOAT = "NUMERO_FLOAT"
    PARIZQ = "PARIZQ"
    PARDER = "PARDER"
    LLAVEIZQ = "LLAVEIZQ"
    LLAVEDER = "LLAVEDER"
    PUNTOCOMA = "PUNTOCOMA"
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
                'retorna': TipoToken.RETORNA,
                'int': TipoToken.INT,
                'float': TipoToken.FLOAT,
                'void': TipoToken.VOID
            }
            
            if palabra in reservadas:
                return Token(reservadas[palabra], palabra, self.linea)
            return Token(TipoToken.ID, palabra, self.linea)
        
        # Números (enteros o flotantes)
        if ch.isdigit():
            inicio = self.posicion
            es_float = False
            while self.posicion < len(self.fuente) and (self.fuente[self.posicion].isdigit() or self.fuente[self.posicion] == '.'):
                if self.fuente[self.posicion] == '.':
                    es_float = True
                self.posicion += 1
            num_str = self.fuente[inicio:self.posicion]
            if es_float:
                return Token(TipoToken.NUMERO_FLOAT, float(num_str), self.linea)
            else:
                return Token(TipoToken.NUMERO, int(num_str), self.linea)
        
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
        if ch == ';':
            return Token(TipoToken.PUNTOCOMA, ';', self.linea)
        if ch == '{':
            return Token(TipoToken.LLAVEIZQ, '{', self.linea)
        if ch == '}':
            return Token(TipoToken.LLAVEDER, '}', self.linea)
        
        raise Exception(f"Carácter no reconocido '{ch}' en línea {self.linea}")