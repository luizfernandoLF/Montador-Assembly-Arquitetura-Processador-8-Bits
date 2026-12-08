import re 
import sys
# AL: Luiz Fernando Palheta de Albuquerque
# cm: 22250549


# cada instrução no INSTRUCTION_MAP tem uma "etiqueta" de tipo que diz ao montador
# que tipo de operandos (argumentos) ela espera
#
# R_R = Registrador-Registrador
#   a instrução precisa de dois operandos, e ambos são registradores.
#   ex: ADD R1, R2
#
# R_ADDR = Registrador-Endereço/Valor
#   a instrução precisa de um registrador e um valor numérico (que pode ser
#   um endereço de memória ou um dado imediato).
#   ex: DATA R1, 10
#
# R =  Registrador
#   a instrução precisa de apenas um operando, que é um registrador.
#   ex: JMPR R2
#
# ADDR = Endereço/Valor
#   a instrução precisa de apenas um operando, que é um valor numérico.
#   ex: JMP 0xFF
#
# FLAGS_ADDR = Flags e Endereço
#   é um tipo para os saltos condicionais (como JC, JE, etc)
#   a instrução em si (ex: "JCA") define as flags e ela espera um
#     operando de endereço
#   ex: JC 0x10
#
# NO_OP = Sem Operandos (No OPerands)
#   a instrução não tem nenhum operando depois dela
#   ex: CLF
#
# None = Tratamento Especial
#   usado para instruções como IN e OUT, que têm uma lógica de montagem
#   única que é tratada em um bloco separado

INSTRUCTION_MAP = {
    "ADD":  ("1000", 'R_R'),
    "SHR":  ("1001", 'R_R'),
    "SHL":  ("1010", 'R_R'),
    "NOT":  ("1011", 'R_R'),
    "AND":  ("1100", 'R_R'),
    "OR":   ("1101", 'R_R'),
    "XOR":  ("1110", 'R_R'),
    "CMP":  ("1111", 'R_R'),

    "LD":   ("0000", 'R_R'),
    "ST":   ("0001", 'R_R'),
    "DATA": ("001000", 'R_ADDR'),

    "JMPR": ("001100", 'R'),
    "JMP":  ("01000000", 'ADDR'),
    "JC":   ("0101", 'FLAGS_ADDR'),

    "IN":   ("0111", None), 
    "OUT":  ("0111", None), 

    "CLF":  ("01100000", 'NO_OP')
}
#conforme a última especificação do montador aprimorado, temos que implementar o CLR
#o que eu fiz foi usar o CLF como se fosse um CLR
#quando o CLF é passado no código soziznho, ele é interpretado como CLF mesmo
#quando é passado CLF rx (algum registrador qualquer) ele é interpretado como um CLR
#ele limpa esse registrador
#explico melhor nas partes do código que isso foi implementado

#também foi implementado o HALT na main()

def procura_registrador(registrador: str) -> str:
    #pega um nome de registrador (ex: "R1") e devolve seu código binário (ex: "01")
    #um dicionário para essa tradução simples
    #.lower() deixa tudo em minúsculo para que independente da forma de entrada
    #sempre funcione
    reg_map = {"r0": "00", "r1": "01", "r2": "10", "r3": "11"}
    return reg_map.get(registrador.lower())

def divide_comando(comando_em_texto: str) -> list:
    #pega uma linha de código (ex: "add r1, r2") e a quebra em pedaços: ['add', 'r1', 'r2'].
    #a expressão regular (regex) r"[ ,]+", divide a string
    #usando qualquer combinação de espaços ou vírgulas como separador.

    return [item for item in re.split(r"[ ,]+", comando_em_texto) if item]

def converter_para_hexadecimal(numero_binario: str) -> str:
    #converte um número em formato binário (string) para seu hexadecimal correspondente
    #o .zfill(2) garante que a saída tenha sempre dois dígitos (ex: '0f' em vez de 'f'),
    #pra que a representação em bytes esteja correta

    decimal = int(numero_binario, 2)
    return hex(decimal)[2:].zfill(2)

def converter_para_binario(numero_str: str, bits: int = 8) -> str:
    #converte um número decimal (string) para binário (string)
    #faz o tratamento de números negativos fazendo complemento de 2

    numero_decimal = int(numero_str)
    if numero_decimal >= 0:
        #para positivos, a conversão é direta. .zfill() preenche com zeros à esquerda.
        return bin(numero_decimal)[2:].zfill(bits)
    else:
        #complemento de dois para negativos
        return bin((1 << bits) + numero_decimal)[2:]

def tratamento_de_endereco(endereco_str: str, linha_num: int, labels: dict, check_type: str = None) -> str:
    #essa é uma função tradutora universal de números, ela aceita entradas (endereço ou dado) em
    #decimal, hexadecimal, binário ou um label, e o valida de acordo com as regras:
    #1 - Verifica se o operando é um label e o substitui por seu endereço numérico
    #2 - Se não for label, converte o número (decimal, hexa ou binário) para um valor decimal
    #3 - Valida se o valor está dentro da faixa permitida (para dados ou endereços)
    #4 - Converte o valor final para uma string hexadecimal de 2 caracteres (1 byte)
    numero_decimal = 0
    
    if endereco_str.lower() in labels:
        numero_decimal = labels[endereco_str.lower()]
    else:
        is_hex_input = "0x" in endereco_str.lower()
        is_bin_input = "0b" in endereco_str.lower()

        try:
            if is_hex_input:
                numero_decimal = int(endereco_str, 16)
            elif is_bin_input:
                numero_decimal = int(endereco_str, 2)
            else: 
                numero_decimal = int(endereco_str)
        except ValueError:
            sys.exit(f"ERRO na linha {linha_num}: Formato de número inválido ou label desconhecido '{endereco_str}'.")

    #validação para endereços (usado por JMP, JCAEZ, etc.)
    if check_type == 'data':
        if not (-128 <= numero_decimal <= 255): #permite 8 bits com ou sem sinal
             sys.exit(f"ERRO de Overflow de Dados na linha {linha_num}: Valor '{endereco_str}' ({numero_decimal}) fora da faixa permitida (-128 a 255).")
    elif check_type == 'address':
        if not (0 <= numero_decimal <= 255):
            sys.exit(f"ERRO de Endereço Inválido na linha {linha_num}: Valor '{endereco_str}' ({numero_decimal}) fora da faixa permitida (0 a 255).")
    
    binario = converter_para_binario(str(numero_decimal))
    return converter_para_hexadecimal(binario)

def flags_caez(comando: str) -> str:
    #essa função checa a presença das letras 'c', 'a', 'e', 'z' na instrução e cria a
    #a máscara de 4 bits que diz pro processador quais flags verificar.
    bits = "0000"  #começa com todas as flags desligadas
    if "c" in comando: bits = "1" + bits[1:]
    if "a" in comando: bits = bits[:1] + "1" + bits[2:]
    if "e" in comando: bits = bits[:2] + "1" + bits[3:]
    if "z" in comando: bits = bits[:3] + "1"
    return bits

def get_instruction_size(instrucao: str, partes: list) -> int:
#essa função pega uma instrução e verifica se é um salto condicional, se sim, são 2 bytes
#se não for uma instrução real, são 0 bytes (por enquanto)
#é uma instrução real que precisa de um endereço ou dado extra? se sim, são 2 bytes
#é uma instrução real e mais simples? Se sim, é 1 byte
    jumps_condicionais = ["JC", "JA", "JE", "JZ", "JCA", "JCE", "JCZ", "JCAE", "JCAZ", "JCEZ", "JCAEZ", "JAE", "JAZ", "JAEZ", "JEZ"]
    if instrucao in jumps_condicionais or (len(instrucao) > 2 and instrucao.startswith('J') and instrucao not in ["JMP", "JMPR"]):
        return 2

    if instrucao not in INSTRUCTION_MAP:
        return 0 #se a instrução tá fora do instruction map/não existe

    _, tipo = INSTRUCTION_MAP[instrucao] #var descartável

    if tipo in ['R_ADDR', 'ADDR', 'FLAGS_ADDR']:
        return 2
    elif tipo in ['R_R', 'R', 'NO_OP'] or instrucao in ["IN", "OUT"]:
        return 1
    return 0

def main():

    #verifica se tem 3 parâmetros no terminal (montador_final.py, entrada.asm, saida.txt)
    #se não, ele sai
    if len(sys.argv) != 3:
        sys.exit()
    
    file_assembly = sys.argv[1]
    file_txt = sys.argv[2]

    try:
        with open(file_assembly) as f_in:
            lines = [line.split(";")[0].strip() for line in f_in]
            lines = [line for line in lines if line]
    except FileNotFoundError:
        sys.exit(f"ERRO: Arquivo de entrada '{file_assembly}' não encontrado.")

    #análise de labels e expansão de pseudo-instruções
    labels = {}
    intermediate_code = []
    address_counter = 0

    for i, line in enumerate(lines):
        original_line_num = i + 1
        
        if ":" in line:
            label_part, instruction_part = line.split(":", 1)
            label = label_part.strip().lower()
            if not label: sys.exit(f"ERRO na linha {original_line_num}: Label vazio encontrado.")
            labels[label] = address_counter
            line = instruction_part.strip()
        
        if not line: continue 

        partes = divide_comando(line)
        instrucao = partes[0].upper()
        
        # Expansão de pseudo-instruções
        if instrucao == "HALT":
            #HALT é implementado como um JMP para o próprio endereço, criando um loop infinito
            #o Halt é meio que um apelido pro JMP nesse caso, quando o processador lê HALTT ele substitui por JMP
            #halt foi feito para pular, por exemplo, para a linha 50 (jmp 50)
            #quando ele chega lá, o processador vê que a instrução é halt (jmp) 50 e pula pra posição
            #50 de novo, ficando num loop
            #quando o montador está lendo o código pela primeira vez, ele mantém um contador de endereços (address_counter)
            #então ele substitui o HALT por jmp e o endereço atual (jmp 50 por exemplo)
            #ficando nesse loop de ficar pulando pro mesmo endereço e 'encerrando' o programa
            
            intermediate_code.append((original_line_num, f"JMP {address_counter}"))
            address_counter += get_instruction_size("JMP", ["JMP", str(address_counter)])
        
        
        elif instrucao == "MOVE" and len(partes) == 3:
            dest, src = partes[1], partes[2]
            #expande para: XOR src, dest | XOR dest, src.
            #efetivamente faz dest=src, mas altera o src original para (src XOR dest)
            intermediate_code.append((original_line_num, f"XOR {src}, {dest}"))
            address_counter += 1
            intermediate_code.append((original_line_num, f"XOR {dest}, {src}"))
            address_counter += 1

            #instrução CLR
            #esse bloco elif vai verificar duas coisas
            #se a instrução é CLF ou CLR como eu explique no começo do código
            #se a linha tem duas partes (instrução + registrador)
            #se a resposta for sim para as duas condições, ele trata CLF como CLR
            #e limpa o registrador boladation
        elif (instrucao == "CLF" or instrucao == "CLR") and len(partes) == 2:
            reg = partes[1]
            #expande para: XOR reg, reg
            intermediate_code.append((original_line_num, f"XOR {reg}, {reg}"))
            address_counter += 1
        else:
            #Se for uma instrução normal, apenas a adiciona e atualiza o endereço.
            intermediate_code.append((original_line_num, line))
            address_counter += get_instruction_size(instrucao, partes)

    #geração do código hexadecimal 
    comandos_em_hexadecimal = []
    for linha_original, comando_str in intermediate_code:
        linha_atual = linha_original
        partes = divide_comando(comando_str)
        instrucao = partes[0].upper()
        
        jumps_condicionais = ["JC", "JA", "JE", "JZ", "JCA", "JCE", "JCZ", "JCAE", "JCAZ", "JCEZ", "JCAEZ", "JAE", "JAZ", "JAEZ", "JEZ"]
        if instrucao not in INSTRUCTION_MAP and instrucao not in jumps_condicionais:
            sys.exit(f"ERRO na linha {linha_atual}: Instrução desconhecida '{instrucao}'.")

        if (instrucao in jumps_condicionais) or (len(instrucao) > 2 and instrucao.startswith('J') and instrucao not in ["JMP", "JMPR"]):
            opcode_base = INSTRUCTION_MAP["JC"][0]
            flag_bits = flags_caez(instrucao.lower())
            opcode_final = converter_para_hexadecimal(opcode_base + flag_bits)
            
            if len(partes) != 2: sys.exit(f"ERRO na linha {linha_atual}: Instrução '{instrucao}' espera 1 operando (endereço).")
            endereco = tratamento_de_endereco(partes[1], linha_atual, labels, check_type='address')
            comandos_em_hexadecimal.extend([opcode_final, endereco])
            continue

        opcode, tipo = INSTRUCTION_MAP[instrucao]

        if tipo == 'R_R': #instruções com dois registradores (ex: ADD R1, R2)
            if len(partes) != 3: sys.exit(f"ERRO na linha {linha_atual}: Instrução '{instrucao}' espera 2 operandos (registradores).")
            r1 = procura_registrador(partes[1])
            r2 = procura_registrador(partes[2])
            if r1 is None or r2 is None: sys.exit(f"ERRO na linha {linha_atual}: Registrador inválido em '{' '.join(partes)}'.")
                        
            #a arquitetura do ADD exige a inversão dos operandos no código binário
            #ou seja, r2 r1
            #mas é só aqui no ADD que faz isso

            if instrucao == "ADD": 
                opcode_final = converter_para_hexadecimal(opcode + r2 + r1)
            else:
                opcode_final = converter_para_hexadecimal(opcode + r1 + r2)
            
            comandos_em_hexadecimal.append(opcode_final)

        elif tipo == 'R_ADDR': #instruções com registrador e valor/endereço (ex: DATA R1, 10).
            if len(partes) != 3: sys.exit(f"ERRO na linha {linha_atual}: Instrução '{instrucao}' espera 2 operandos (registrador, valor).")
            r1 = procura_registrador(partes[1])
            if r1 is None: sys.exit(f"ERRO na linha {linha_atual}: Registrador inválido.")
            
            opcode_final = converter_para_hexadecimal(opcode + r1)
            dado = tratamento_de_endereco(partes[2], linha_atual, labels, check_type='data')
            comandos_em_hexadecimal.extend([opcode_final, dado])

        elif tipo == 'R': #instruções com um registrador (ex: JMPR R1)
            if len(partes) != 2: sys.exit(f"ERRO na linha {linha_atual}: Instrução '{instrucao}' espera 1 operando (registrador).")
            r1 = procura_registrador(partes[1])
            if r1 is None: sys.exit(f"ERRO na linha {linha_atual}: Registrador inválido.")
            opcode_final = converter_para_hexadecimal(opcode + r1)
            comandos_em_hexadecimal.append(opcode_final)

        elif tipo == 'ADDR': #instruções com apenas um endereço (ex: JMP 0x10)
            if len(partes) != 2: sys.exit(f"ERRO na linha {linha_atual}: Instrução '{instrucao}' espera 1 operando (endereço).")
            opcode_final = converter_para_hexadecimal(opcode)
            endereco = tratamento_de_endereco(partes[1], linha_atual, labels, check_type='address')
            comandos_em_hexadecimal.extend([opcode_final, endereco])

        #instruções sem operandos (ex: CLF)
        #aqui fica o CLF padrão, quando é passado sem parâmetro
        #ele funciona como o CLF mesmo
        elif tipo == 'NO_OP': 
            if len(partes) != 1: sys.exit(f"ERRO na linha {linha_atual}: Instrução '{instrucao}' não espera operandos.")
            comandos_em_hexadecimal.append(converter_para_hexadecimal(opcode))
            
        elif instrucao in ["IN", "OUT"]: #lógica só pra I/O
            if len(partes) != 3: sys.exit(f"ERRO na linha {linha_atual}: Instrução '{instrucao}' espera 2 operandos (tipo, registrador).")
            tipo_io = partes[1].lower() #guarda a segunda parte da instrução (data ou addr por exemplo)
            r1 = procura_registrador(partes[2])
            if r1 is None: sys.exit(f"ERRO na linha {linha_atual}: Registrador inválido.")

            if tipo_io not in ['data', 'addr']:
                sys.exit(f"ERRO na linha {linha_atual}: Tipo de I/O inválido '{partes[1]}'. Use 'data' ou 'addr'.")


            #constrói o opcode de I/O bit a bit
            #essa parte monta o opcode final de 8 bits pedaço por pedaço
            #o processador foi projetado pra que o mesmo opcode base (0111) sirva para todas as 4 variações de I/O,
            #e os bits seguintes definem a operação exata
            opcode_final_bin = INSTRUCTION_MAP[instrucao][0] #começa com o código base pra I/O, que é 0111
            opcode_final_bin += "0" if instrucao == "IN" else "1" #adiciona o próximo bit, 0 se a instrução for IN (entrada) ou 1 se for OUT (saída)
            opcode_final_bin += "0" if tipo_io == "data" else "1" #adiciona o bit seguinte, 0 se o tipo for data ou 1 se for addr
            
            #essa linha pega o opcode que acabamos de montar
            #adiciona os 2 bits do registrador no final, ex: 00 se for R0
            #aí com o byte completo o converter_para_hexadecimal, converte para
            #o formato hexadecimal e o adiciona a lista de comandos
            comandos_em_hexadecimal.append(converter_para_hexadecimal(opcode_final_bin + r1))

    with open(file_txt, "w") as arquivo:
        arquivo.write("v3.0 hex words plain\n")
        for comando in comandos_em_hexadecimal:
            arquivo.write(comando + "\n")
            
    print(f"Montagem concluída com sucesso! Arquivo '{file_txt}' gerado.")

if __name__ == "__main__":
    main()