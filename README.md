# Montador (Assembler) para Arquitetura de 8 Bits

Montador de duas passagens desenvolvido em Python que traduz código Assembly customizado para código de máquina hexadecimal compatível com o formato de memória do simulador **Logisim** (`v3.0 hex words plain`).

## Arquitetura Alvo

O projeto foi projetado para uma CPU didática de 8 bits (baseada na arquitetura *Butinas / Scott CPU*) com as seguintes características:

- **Registradores de propósito geral:** 4 registradores de 8 bits (`R0`, `R1`, `R2`, `R3`)
- **Espaço de endereçamento:** 8 bits (256 posições de memória, `0x00` a `0xFF`)
- **Tamanho das instruções:** Variável (1 ou 2 bytes, conforme o tipo de operando)
- **Flags de condição:** `C` (*Carry*), `A` (*Above / A > B*), `E` (*Equal / A == B*), `Z` (*Zero*)
- **Barramento de I/O:** Suporte a instruções de entrada e saída nos modos `data` e `addr`

## Conjunto de Instruções Suportadas

| Categoria | Mnemônicos | Tamanho | Descrição |
| :--- | :--- | :---: | :--- |
| **ULA (Registrador-Registrador)** | `ADD`, `SHR`, `SHL`, `NOT`, `AND`, `OR`, `XOR`, `CMP` | 1 byte | Operações aritméticas, lógicas e de deslocamento entre dois registradores (`Rx, Ry`). |
| **Memória e Dados** | `LD`, `ST` | 1 byte | Leitura e escrita na memória utilizando endereçamento indireto por registrador. |
| **Carregamento Imediato** | `DATA` | 2 bytes | Carrega um valor imediato de 8 bits (`-128` a `255`, com suporte a complemento de dois) em um registrador. |
| **Saltos Incondicionais** | `JMPR` / `JMP` | 1 / 2 bytes | Salto para endereço armazenado em registrador (`JMPR`) ou endereço imediato/label (`JMP`). |
| **Saltos Condicionais** | `JC`, `JA`, `JE`, `JZ` e combinações (`JCAEZ`) | 2 bytes | Salto condicional baseado na máscara de 4 bits das flags (`C`, `A`, `E`, `Z`). |
| **Entrada e Saída (I/O)** | `IN`, `OUT` | 1 byte | Leitura e escrita de dados ou endereços em periféricos (`IN data R0`, `OUT addr R1`). |
| **Controle** | `CLF` | 1 byte | Limpa todas as flags da ULA. |

### Pseudo-instruções

Na primeira passagem, o montador expande automaticamente pseudo-instruções para instruções nativas da arquitetura:

- **`HALT`**: Expandida para um salto infinito (`JMP <endereço_atual>`), encerrando a execução do programa.
- **`CLR Rx` / `CLF Rx`**: Expandida para `XOR Rx, Rx`, zerando o registrador especificado.
- **`MOVE Rx, Ry`**: Expandida para uma sequência de instruções `XOR` para transferência de valores entre registradores.

## Funcionalidades do Montador

- **Montagem em duas passagens:**
  1. **Análise e mapeamento:** Remove comentários (`;`), calcula o deslocamento de bytes por instrução, resolve *labels* (rótulos) para endereços físicos e expande pseudo-instruções.
  2. **Codificação binária e hexadecimal:** Converte mnemônicos e operandos em opcodes de 8 bits, aplicando complemento de dois para números negativos e formatando cada byte em hexadecimal de 2 dígitos.
- **Múltiplas bases numéricas:** Aceita operandos imediatos e endereços em decimal (`10`), hexadecimal (`0x0A`), binário (`0b1010`) ou via *labels*.
- **Validação e tratamento de erros:** Verifica sintaxe, quantidade de operandos, registradores válidos e limites de faixa (*overflow* de dados/endereços), exibindo o número exato da linha em caso de falha.

## Como Executar

### Pré-requisitos
- Python 3.8 ou superior (utiliza apenas bibliotecas padrão: `re` e `sys`).

### Uso via Terminal

```bash
python montador_final.py entrada.asm saida.txt
```

### Exemplo de Entrada (`entrada.asm`)

```asm
; Inicializa registradores e realiza soma simples
DATA R0, 15
DATA R1, 0x0A
ADD R0, R1
OUT data R0
HALT
```

## Exemplo de Saída
```
**saida.txt**
v3.0 hex words plain
20
0f
21
0a
84
78
40
06
```
