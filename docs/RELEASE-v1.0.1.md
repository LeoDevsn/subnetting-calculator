# Calculadora IPv4 e Subnetting v1.0.1

O modo didático do site e do terminal passa a seguir a sequência do código original de Leonardo Santos, preservado em `legacy/main_original.py`.

- Separação dos quatro octetos e identificação do octeto em que calcular.
- Bits restantes no octeto, potência de 2 para o bloco e `256 - bloco` para a máscara.
- Máscara parcial e completa, divisão inteira, início e fim do intervalo.
- Cópias das listas, troca do octeto selecionado e preenchimento dos posteriores com 0 ou 255.
- Rede, broadcast, primeiro e último host e classificação explicados com os valores informados.
- Casos `/0`, `/31`, `/32` e limites `/8`, `/16`, `/24` tratados no passo a passo.
- Contas e explicações com letras maiores; visualização binária opcional ao final.
- Novo cache da PWA para distribuir a atualização aos dispositivos que já instalaram o app.

Exemplo: para `192.168.106.25/22`, o passo a passo mostra `24 - 22 = 2`, `2 ** 2 = 4`, `256 - 4 = 252`, `106 // 4 = 26`, `26 × 4 = 104` e `104 + 4 - 1 = 107`. Depois, monta `192.168.104.0` e `192.168.107.255` a partir das listas de octetos.
