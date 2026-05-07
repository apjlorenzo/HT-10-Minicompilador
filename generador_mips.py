from sintactico import (NodoAST, NodoPrograma, NodoAsignacion, NodoEscribir,
                        NodoSi, NodoNumero, NodoVariable, NodoOperacionBinaria,
                        NodoDeclaracionFuncion)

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
