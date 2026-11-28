// Sequência do main.py original: octeto → bloco → máscara → intervalo → listas.
export function didacticSteps(r) {
  const steps = [];
  const add = (title, explanation, ...calculations) =>
    steps.push({ title, explanation, calculations });
  const number = (value) => value.toLocaleString("pt-BR");
  const lista = (values) => "[" + values.join(", ") + "]";
  const octetos = r.ip.split(".");
  add(
    "Dados informados",
    "Um IPv4 tem quatro octetos de 8 bits: 4 × 8 = 32 bits.",
    `IPv4: ${r.ip} | Prefixo CIDR: /${r.prefix}`,
    `Bits de rede: ${r.prefix}. Bits de host: 32 - ${r.prefix} = ${r.host_bits}.`,
  );
  add(
    "Octetos do IPv4",
    "Separando o endereço nos pontos, como no código original.",
    `Lista original: ${lista(octetos)}`,
    ...octetos.map((value, i) => `${i + 1}º octeto: ${value}`),
  );
  if (r.prefix === 32) {
    add(
      "Prefixo /32: endereço individual",
      "Os quatro octetos pertencem à rede. Não sobram bits de host nem um octeto para dividir em blocos.",
      "Bits de host: 32 - 32 = 0",
      "Total de endereços: 2 ** 0 = 1",
      "Máscara: [255, 255, 255, 255] = 255.255.255.255",
    );
    add(
      "Endereço e hosts",
      "O único endereço é o próprio IPv4 informado.",
      `Endereço de rede: ${r.network}`,
      `Primeiro host: ${r.first_host}`,
      `Último host: ${r.last_host}`,
      "Hosts utilizáveis: 1",
      "Broadcast: não se aplica.",
    );
  } else {
    const indice_octeto = Math.floor(r.prefix / 8);
    const bits_restantes = 8 - (r.prefix % 8);
    const bloco = 2 ** bits_restantes;
    const valor_mascara = 256 - bloco;
    const octeto_calculo = Number(octetos[indice_octeto]);
    const explanation =
      r.prefix === 0
        ? "Em /0, nenhum bit pertence à rede. Começamos no 1º octeto, com os 8 bits disponíveis."
        : r.prefix % 8 === 0
          ? `O prefixo /${r.prefix} completa ${indice_octeto} octeto(s) de rede. O primeiro octeto de hosts é o ${indice_octeto + 1}º, com 8 bits disponíveis.`
          : `/${r.prefix} está entre /${indice_octeto * 8 + 1} e /${indice_octeto * 8 + 7}. O cálculo será no ${indice_octeto + 1}º octeto; os anteriores já são de rede.`;
    add(
      "Identificando o octeto",
      explanation,
      `Octeto do cálculo: ${indice_octeto + 1}º octeto`,
      `Bits de rede nesse octeto: ${r.prefix} - ${indice_octeto * 8} = ${r.prefix % 8}`,
      `Bits restantes nesse octeto: ${(indice_octeto + 1) * 8} - ${r.prefix} = ${bits_restantes}`,
    );
    add(
      "Calculando o bloco",
      "O bloco é o tamanho de cada intervalo no octeto selecionado.",
      `Bloco = 2 ** bits restantes = 2 ** ${bits_restantes} = ${bloco}`,
      `Os blocos avançam de ${bloco} em ${bloco} no ${indice_octeto + 1}º octeto.`,
    );
    add(
      "Calculando a máscara",
      "Subtraímos o bloco de 256 para obter o valor da máscara nesse octeto.",
      `Valor da máscara = 256 - bloco = 256 - ${bloco} = ${valor_mascara}`,
    );
    add(
      "Selecionando o octeto",
      "Usamos o valor do IPv4 na posição identificada.",
      `IPv4: ${r.ip}`,
      `Octeto selecionado: ${indice_octeto + 1}º → ${octeto_calculo}`,
    );
    add(
      "Total de endereços e hosts",
      r.prefix === 31
        ? "Em /31 ponto a ponto, os dois endereços são utilizáveis; não reservamos rede e broadcast."
        : "Reservamos um endereço para a rede e um para o broadcast.",
      `Bits de host: 32 - ${r.prefix} = ${r.host_bits}`,
      `Total de endereços = 2 ** ${r.host_bits} = ${number(r.total)}`,
      r.prefix === 31
        ? "Hosts utilizáveis: 2 (enlace ponto a ponto, RFC 3021)."
        : `Hosts utilizáveis = ${number(r.total)} - 2 = ${number(r.hosts)}`,
    );
    const octetos_mascara = ["0", "0", "0", "0"];
    octetos_mascara[indice_octeto] = String(valor_mascara);
    const parcial = lista(octetos_mascara);
    for (let i = 0; i < indice_octeto; i++) octetos_mascara[i] = "255";
    add(
      "Montando a máscara",
      "Colocamos 255 nos octetos anteriores, o valor calculado no selecionado e 0 nos posteriores.",
      `Máscara parcial: ${parcial}`,
      `Máscara completa: ${lista(octetos_mascara)}`,
      `Máscara de sub-rede: ${octetos_mascara.join(".")}`,
    );
    const quantidade_blocos = Math.floor(octeto_calculo / bloco);
    const inicio_bloco = quantidade_blocos * bloco;
    const fim_bloco = inicio_bloco + bloco - 1;
    add(
      "Calculando o intervalo",
      "A divisão inteira (//) conta os blocos completos. Multiplicamos para achar o início; somamos o bloco e tiramos 1 para achar o fim.",
      `Blocos completos: ${octeto_calculo} // ${bloco} = ${quantidade_blocos} (resto ${octeto_calculo % bloco})`,
      `Início do bloco: ${quantidade_blocos} × ${bloco} = ${inicio_bloco}`,
      `Fim do bloco: ${inicio_bloco} + ${bloco} - 1 = ${fim_bloco}`,
      `O octeto ${octeto_calculo} está no intervalo de ${inicio_bloco} a ${fim_bloco}.`,
    );
    const octetos_rede = octetos.slice();
    const octetos_broadcast = octetos.slice();
    octetos_rede[indice_octeto] = String(inicio_bloco);
    octetos_broadcast[indice_octeto] = String(fim_bloco);
    const limite = r.prefix === 31 ? "segundo endereço" : "broadcast";
    const label = limite[0].toUpperCase() + limite.slice(1);
    add(
      "Preparando a rede e o último endereço",
      "Copiamos a lista original e trocamos somente o octeto selecionado pelo início e pelo fim do bloco.",
      `Lista original: ${lista(octetos)}`,
      `Rede: trocando o ${indice_octeto + 1}º octeto por ${inicio_bloco} → ${lista(octetos_rede)}`,
      `${label}: trocando o ${indice_octeto + 1}º octeto por ${fim_bloco} → ${lista(octetos_broadcast)}`,
    );
    for (let i = indice_octeto + 1; i < 4; i++) {
      octetos_rede[i] = "0";
      octetos_broadcast[i] = "255";
    }
    add(
      "Preenchendo os octetos restantes",
      indice_octeto < 3
        ? "Na rede, preenchemos os octetos posteriores com 0. No último endereço, preenchemos com 255. Os anteriores são preservados."
        : "O cálculo foi no 4º octeto. Não há octetos posteriores para preencher.",
      `Lista da rede: ${lista(octetos_rede)}`,
      `Lista do ${limite}: ${lista(octetos_broadcast)}`,
    );
    add(
      "Montando os endereços",
      "Unimos os quatro octetos com pontos.",
      `Endereço de rede: ${octetos_rede.join(".")}`,
      `${label}: ${octetos_broadcast.join(".")}`,
      ...(r.prefix === 31
        ? ["Broadcast: não se aplica em /31 ponto a ponto."]
        : []),
    );
    add(
      "Primeiro e último host",
      r.prefix === 31
        ? "Os dois extremos do /31 são hosts em enlace ponto a ponto."
        : "Somamos 1 à rede e subtraímos 1 do broadcast, considerando o endereço IPv4 completo.",
      r.prefix === 31
        ? `Primeiro host: ${r.first_host}`
        : `Primeiro host: ${r.network} + 1 endereço = ${r.first_host}`,
      r.prefix === 31
        ? `Último host: ${r.last_host}`
        : `Último host: ${r.broadcast} - 1 endereço = ${r.last_host}`,
    );
  }
  const reason =
    r.prefix === 32
      ? "O prefixo /32 representa um endereço individual."
      : r.prefix === 31
        ? "Em /31 ponto a ponto, ambos os endereços são hosts."
        : r.ip === r.network
          ? "O IPv4 informado é igual ao endereço de rede."
          : r.ip === r.broadcast
            ? "O IPv4 informado é igual ao broadcast."
            : "O IPv4 informado fica entre o primeiro e o último host.";
  add(
    "Classificação do IPv4",
    reason,
    `Classificação: ${r.classification}`,
    r.note,
  );
  return steps;
}
