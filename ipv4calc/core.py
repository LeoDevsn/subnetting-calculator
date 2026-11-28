"""Matemática explícita; ipaddress é usado somente como referência nos testes."""
from dataclasses import asdict, dataclass


def validate_ip(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("Informe o IPv4 como texto.")
    value = value.strip()
    octets = value.split(".")
    if len(octets) != 4:
        raise ValueError("O IPv4 deve conter quatro octetos separados por pontos.")
    for octet in octets:
        if not octet or not octet.isascii() or not octet.isdigit():
            raise ValueError("Use somente números de 0 a 255 em cada octeto.")
        if len(octet) > 3 or int(octet) > 255:
            raise ValueError("Cada octeto deve ter até três dígitos e valer de 0 a 255.")
        if len(octet) > 1 and octet.startswith("0"):
            raise ValueError("Remova os zeros à esquerda dos octetos (use 1, não 01).")
    return value


def validate_prefix(value: str | int) -> int:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError("O prefixo CIDR deve ser um inteiro entre 0 e 32.")
    text = str(value).strip()
    if text.startswith("/"):
        text = text[1:]
    if not text or not text.isascii() or not text.isdigit() or len(text) > 2:
        raise ValueError("O prefixo CIDR deve ser um inteiro entre 0 e 32.")
    prefix = int(text)
    if not 0 <= prefix <= 32:
        raise ValueError("O prefixo CIDR deve estar entre /0 e /32.")
    return prefix


def to_int(address: str) -> int:
    value = 0
    for octet in address.split("."):
        value = value * 256 + int(octet)
    return value


def to_ip(value: int) -> str:
    return ".".join(str((value // (256 ** power)) % 256) for power in (3, 2, 1, 0))


@dataclass(frozen=True)
class Result:
    ip: str
    prefix: int
    cidr: str
    mask: str
    wildcard: str
    network: str
    broadcast: str | None
    last_address: str
    first_host: str
    last_host: str
    total: int
    hosts: int
    host_bits: int
    block: int
    block_octet: int | None
    classification: str
    note: str

    def as_dict(self) -> dict:
        return asdict(self)


def calculate(ip: str, prefix: str | int) -> Result:
    ip = validate_ip(ip)
    prefix = validate_prefix(prefix)
    host_bits = 32 - prefix
    total = 2 ** host_bits
    address = to_int(ip)
    network = (address // total) * total
    last = network + total - 1
    mask = 2 ** 32 - total
    if prefix == 32:
        first_host = last_host = network
        hosts = 1
        classification = "Endereço individual"
        note = "Uma rota /32 identifica um único endereço; não há broadcast de sub-rede."
    elif prefix == 31:
        first_host, last_host, hosts = network, last, 2
        classification = "Host ponto a ponto"
        note = "Em enlaces ponto a ponto /31, ambos os endereços são utilizáveis (RFC 3021)."
    else:
        first_host, last_host, hosts = network + 1, last - 1, total - 2
        classification = ("Endereço de rede" if address == network else
                          "Endereço de broadcast" if address == last else "Host utilizável")
        note = ("/0 abrange todo o espaço IPv4 e é usado na rota padrão. A contagem é "
                "aritmética: não significa que todos os endereços sejam atribuíveis."
                if prefix == 0 else
                "A faixa de hosts segue a regra da sub-rede; endereços especiais do IPv4 podem ter restrições de uso.")
    block_octet = None if prefix == 32 else prefix // 8 + 1
    block = 1 if prefix == 32 else 2 ** (8 - prefix % 8)
    return Result(ip, prefix, f"{to_ip(network)}/{prefix}", to_ip(mask),
                  to_ip(total - 1), to_ip(network), to_ip(last) if prefix <= 30 else None,
                  to_ip(last), to_ip(first_host), to_ip(last_host), total, hosts,
                  host_bits, block, block_octet, classification, note)


def didactic_steps(result: Result) -> list[dict]:
    """Executa a sequência por octetos e blocos do main.py original de Leonardo."""
    steps = []
    def add(title, explanation, *calculations):
        steps.append({'title': title, 'explanation': explanation,
                      'calculations': list(calculations)})
    def number(value):
        return f'{value:,}'.replace(',', '.')
    def lista(values):
        return '[' + ', '.join(str(value) for value in values) + ']'

    octetos = result.ip.split('.')
    add('Dados informados', 'Um IPv4 tem quatro octetos de 8 bits: 4 × 8 = 32 bits.',
        f'IPv4: {result.ip} | Prefixo CIDR: /{result.prefix}',
        f'Bits de rede: {result.prefix}. Bits de host: 32 - {result.prefix} = {result.host_bits}.')
    add('Octetos do IPv4', 'Separando o endereço nos pontos, como no código original.',
        f'Lista original: {lista(octetos)}',
        *(f'{i + 1}º octeto: {value}' for i, value in enumerate(octetos)))

    if result.prefix == 32:
        add('Prefixo /32: endereço individual',
            'Os quatro octetos pertencem à rede. Não sobram bits de host nem um octeto para dividir em blocos.',
            'Bits de host: 32 - 32 = 0', 'Total de endereços: 2 ** 0 = 1',
            'Máscara: [255, 255, 255, 255] = 255.255.255.255')
        add('Endereço e hosts', 'O único endereço é o próprio IPv4 informado.',
            f'Endereço de rede: {result.network}', f'Primeiro host: {result.first_host}',
            f'Último host: {result.last_host}', 'Hosts utilizáveis: 1', 'Broadcast: não se aplica.')
    else:
        indice_octeto = result.prefix // 8
        bits_restantes = 8 - result.prefix % 8
        bloco = 2 ** bits_restantes
        valor_mascara = 256 - bloco
        octeto_calculo = int(octetos[indice_octeto])
        if result.prefix == 0:
            explanation = 'Em /0, nenhum bit pertence à rede. Começamos no 1º octeto, com os 8 bits disponíveis.'
        elif result.prefix % 8 == 0:
            explanation = (f'O prefixo /{result.prefix} completa {indice_octeto} octeto(s) de rede. '
                           f'O primeiro octeto de hosts é o {indice_octeto + 1}º, com 8 bits disponíveis.')
        else:
            explanation = (f'/{result.prefix} está entre /{indice_octeto * 8 + 1} e /{indice_octeto * 8 + 7}. '
                           f'O cálculo será no {indice_octeto + 1}º octeto; os anteriores já são de rede.')
        add('Identificando o octeto', explanation,
            f'Octeto do cálculo: {indice_octeto + 1}º octeto',
            f'Bits de rede nesse octeto: {result.prefix} - {indice_octeto * 8} = {result.prefix % 8}',
            f'Bits restantes nesse octeto: {(indice_octeto + 1) * 8} - {result.prefix} = {bits_restantes}')
        add('Calculando o bloco', 'O bloco é o tamanho de cada intervalo no octeto selecionado.',
            f'Bloco = 2 ** bits restantes = 2 ** {bits_restantes} = {bloco}',
            f'Os blocos avançam de {bloco} em {bloco} no {indice_octeto + 1}º octeto.')
        add('Calculando a máscara', 'Subtraímos o bloco de 256 para obter o valor da máscara nesse octeto.',
            f'Valor da máscara = 256 - bloco = 256 - {bloco} = {valor_mascara}')
        add('Selecionando o octeto', 'Usamos o valor do IPv4 na posição identificada.',
            f'IPv4: {result.ip}', f'Octeto selecionado: {indice_octeto + 1}º → {octeto_calculo}')
        add('Total de endereços e hosts',
            'Em /31 ponto a ponto, os dois endereços são utilizáveis; não reservamos rede e broadcast.'
            if result.prefix == 31 else 'Reservamos um endereço para a rede e um para o broadcast.',
            f'Bits de host: 32 - {result.prefix} = {result.host_bits}',
            f'Total de endereços = 2 ** {result.host_bits} = {number(result.total)}',
            'Hosts utilizáveis: 2 (enlace ponto a ponto, RFC 3021).' if result.prefix == 31 else
            f'Hosts utilizáveis = {number(result.total)} - 2 = {number(result.hosts)}')
        octetos_mascara = ['0', '0', '0', '0']
        octetos_mascara[indice_octeto] = str(valor_mascara)
        parcial = lista(octetos_mascara)
        for i in range(indice_octeto):
            octetos_mascara[i] = '255'
        add('Montando a máscara',
            'Colocamos 255 nos octetos anteriores, o valor calculado no selecionado e 0 nos posteriores.',
            f'Máscara parcial: {parcial}', f'Máscara completa: {lista(octetos_mascara)}',
            f'Máscara de sub-rede: {".".join(octetos_mascara)}')
        quantidade_blocos = octeto_calculo // bloco
        inicio_bloco = quantidade_blocos * bloco
        fim_bloco = inicio_bloco + bloco - 1
        add('Calculando o intervalo',
            'A divisão inteira (//) conta os blocos completos. Multiplicamos para achar o início; somamos o bloco e tiramos 1 para achar o fim.',
            f'Blocos completos: {octeto_calculo} // {bloco} = {quantidade_blocos} (resto {octeto_calculo % bloco})',
            f'Início do bloco: {quantidade_blocos} × {bloco} = {inicio_bloco}',
            f'Fim do bloco: {inicio_bloco} + {bloco} - 1 = {fim_bloco}',
            f'O octeto {octeto_calculo} está no intervalo de {inicio_bloco} a {fim_bloco}.')
        octetos_rede = octetos.copy()
        octetos_broadcast = octetos.copy()
        octetos_rede[indice_octeto] = str(inicio_bloco)
        octetos_broadcast[indice_octeto] = str(fim_bloco)
        limite = 'segundo endereço' if result.prefix == 31 else 'broadcast'
        add('Preparando a rede e o último endereço',
            'Copiamos a lista original e trocamos somente o octeto selecionado pelo início e pelo fim do bloco.',
            f'Lista original: {lista(octetos)}',
            f'Rede: trocando o {indice_octeto + 1}º octeto por {inicio_bloco} → {lista(octetos_rede)}',
            f'{limite.capitalize()}: trocando o {indice_octeto + 1}º octeto por {fim_bloco} → {lista(octetos_broadcast)}')
        for i in range(indice_octeto + 1, 4):
            octetos_rede[i] = '0'
            octetos_broadcast[i] = '255'
        add('Preenchendo os octetos restantes',
            'Na rede, preenchemos os octetos posteriores com 0. No último endereço, preenchemos com 255. Os anteriores são preservados.'
            if indice_octeto < 3 else 'O cálculo foi no 4º octeto. Não há octetos posteriores para preencher.',
            f'Lista da rede: {lista(octetos_rede)}', f'Lista do {limite}: {lista(octetos_broadcast)}')
        add('Montando os endereços', 'Unimos os quatro octetos com pontos.',
            f'Endereço de rede: {".".join(octetos_rede)}',
            f'{limite.capitalize()}: {".".join(octetos_broadcast)}',
            *(['Broadcast: não se aplica em /31 ponto a ponto.'] if result.prefix == 31 else []))
        add('Primeiro e último host',
            'Os dois extremos do /31 são hosts em enlace ponto a ponto.' if result.prefix == 31 else
            'Somamos 1 à rede e subtraímos 1 do broadcast, considerando o endereço IPv4 completo.',
            f'Primeiro host: {result.first_host}' if result.prefix == 31 else
            f'Primeiro host: {result.network} + 1 endereço = {result.first_host}',
            f'Último host: {result.last_host}' if result.prefix == 31 else
            f'Último host: {result.broadcast} - 1 endereço = {result.last_host}')

    reason = ('O prefixo /32 representa um endereço individual.' if result.prefix == 32 else
              'Em /31 ponto a ponto, ambos os endereços são hosts.' if result.prefix == 31 else
              'O IPv4 informado é igual ao endereço de rede.' if result.ip == result.network else
              'O IPv4 informado é igual ao broadcast.' if result.ip == result.broadcast else
              'O IPv4 informado fica entre o primeiro e o último host.')
    add('Classificação do IPv4', reason, f'Classificação: {result.classification}', result.note)
    return steps


def detailed_steps(result: Result) -> list[str]:
    lines = []
    for step in didactic_steps(result):
        lines.extend([f'\n===== {step["title"].upper()} =====', step['explanation'], *step['calculations']])
    return lines
