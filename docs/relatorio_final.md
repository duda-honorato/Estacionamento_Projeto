# Relatório Técnico Final — Etapas M2 e M3

## Detecção de Vagas Disponíveis em Estacionamentos por Processamento Digital de Imagens

**Disciplina:** Processamento de Imagens (2026-02)

**Equipe:**
- João Matheus de Oliveira Vieira
- Maria Eduarda de Melo Honorato
- Scheila Carolini da Silva Ceresa

**Repositório:** [Estacionamento_Projeto](https://github.com/duda-honorato/Estacionamento_Projeto.git)

**Vídeo de apresentação M1:** https://youtu.be/5l5vSYWoiJw  
**Vídeo de demonstração M2:** https://youtu.be/Jp9i_GVVrVQ  
**Vídeo de demonstração M3:** [https://youtu.be/QTrZI7WKExQ](https://youtu.be/QTrZI7WKExQ).

---

## 1. Introdução

A identificação de vagas disponíveis em estacionamentos pode ser realizada por meio de técnicas de Processamento Digital de Imagens (PDI). Câmeras fixas permitem analisar as regiões correspondentes às vagas e identificar se estão livres ou ocupadas.

O projeto tem como objetivo desenvolver uma solução em Python e OpenCV para classificar vagas de estacionamento previamente delimitadas, utilizando características extraídas das imagens e métodos de classificação.

O desenvolvimento foi dividido em etapas. Na M2, foi implementado um pipeline de processamento de imagens com classificação baseada principalmente na densidade de bordas. Na M3, o projeto foi ampliado com a extração de características de cor e textura, um classificador multivariado baseado em centroides e novos experimentos para comparar diferentes combinações de atributos.

A pergunta central do projeto é:

*Como utilizar técnicas de Processamento Digital de Imagens para classificar vagas de estacionamento como livres ou ocupadas a partir de imagens capturadas por câmeras fixas?*

### 1.1 Objetivo geral

Desenvolver e avaliar uma solução de Processamento Digital de Imagens capaz de identificar vagas livres e ocupadas, utilizando técnicas de segmentação, extração de características visuais e classificação.

### 1.2 Objetivos específicos

- Delimitar regiões de interesse (ROIs) correspondentes às vagas.
- Implementar um pipeline de pré-processamento e segmentação de imagens.
- Extrair características visuais relacionadas a bordas, intensidade, cor e textura.
- Implementar e comparar métodos de classificação.
- Avaliar os resultados por meio de métricas quantitativas e validação cruzada.
- Investigar os erros e as limitações da solução.
- Manter o código organizado, testável e documentado.

---

## 2. Evolução do Projeto: M1, M2 e M3

Na primeira etapa, o projeto foi proposto para identificar vagas disponíveis em estacionamentos. Após a avaliação da M1, o escopo foi ajustado para concentrar o desenvolvimento na classificação de vagas previamente delimitadas.

Na M2, foi implementado um pipeline de PDI utilizando conversão para escala de cinza, suavização Gaussiana, detecção de bordas com Canny, operações morfológicas e extração de atributos. A classificação foi realizada por meio de um limiar aplicado à densidade de bordas.

Na M3, o projeto avançou para uma abordagem multivariada. Foram adicionadas características de cor no espaço HSV e características de textura calculadas por meio da matriz de coocorrência de níveis de cinza (GLCM). Também foi implementado um classificador baseado em centroides, permitindo avaliar combinações diferentes de atributos.

A M3 também incluiu experimentos de ablação, com o objetivo de verificar a contribuição das características estruturais, de cor e de textura para a classificação.

---

## 3. Dados e Protocolo Experimental

### 3.1 Conjunto de dados

O projeto utiliza imagens do dataset acadêmico PKLot, especificamente do subconjunto da PUCPR, em Curitiba.

O conjunto experimental utilizado nas avaliações descritas neste relatório contém:

- 5 imagens de entrada: `0.png`, `1.png`, `2.png`, `3.png` e `4.png`.
- Resolução de 1280 × 720 pixels.
- 6 regiões de interesse por imagem.
- 30 amostras no total.
- 7 vagas ocupadas e 23 vagas livres.

As coordenadas das vagas são armazenadas em `annotations/vagas.json`, enquanto os rótulos de referência estão registrados em `annotations/rotulos.csv`.

As vagas foram delimitadas manualmente sobre uma imagem de referência. Dessa forma, o projeto concentra sua avaliação na classificação das regiões selecionadas, e não na detecção automática das coordenadas das vagas.

### 3.2 Protocolo Leave-One-Image-Out (LOIO)

Para avaliar a capacidade de classificação em imagens que não participaram do treinamento, foi utilizado o protocolo *Leave-One-Image-Out* (LOIO).

O procedimento funciona da seguinte maneira:

1. Uma das cinco imagens é separada para avaliação.
2. As amostras das outras quatro imagens são utilizadas para treinamento ou calibração.
3. O modelo treinado realiza as previsões para as vagas da imagem separada.
4. O procedimento é repetido até que todas as cinco imagens tenham sido utilizadas como conjunto de avaliação.

Na M3, a normalização das características e o treinamento dos centroides são realizados somente com as amostras de treinamento de cada rodada. Isso evita utilizar informações da imagem de avaliação durante o ajuste do classificador.

Como o conjunto possui apenas cinco imagens e trinta amostras, os resultados devem ser interpretados como uma avaliação experimental exploratória. Eles não comprovam, por si só, a generalização para outras câmeras, estacionamentos ou condições de captura.

---

## 4. Desenvolvimento da M2

### 4.1 Pipeline de processamento

Na M2, foi desenvolvido um pipeline responsável por processar as regiões de interesse e gerar características utilizadas na classificação das vagas.

O fluxo implementado foi:

1. Leitura da imagem.
2. Extração das regiões de interesse (ROIs).
3. Conversão da imagem para escala de cinza.
4. Suavização Gaussiana com kernel 5 × 5.
5. Detecção de bordas pelo algoritmo Canny, com limiares 50 e 150.
6. Aplicação de fechamento morfológico com kernel elíptico 5 × 5.
7. Aplicação de abertura morfológica com kernel elíptico 3 × 3.
8. Análise de componentes conexos, utilizando conectividade 8 e área mínima de 20 pixels.
9. Extração dos atributos visuais.
10. Classificação das vagas por meio de um limiar.

A `densidade_bordas` é calculada diretamente sobre a saída do Canny (etapa 5). Por isso, a morfologia e os componentes conexos (etapas 6 a 8) não influenciam a decisão da baseline: eles só produzem os descritores `area_mascara`, `maior_componente` e `num_componentes`, usados na comparação dos experimentos. Na prática, a baseline é: escala de cinza → suavização Gaussiana 5 × 5 → Canny 50/150 → `densidade_bordas >= 0,076`.

### 4.2 Características extraídas na M2

Foram implementados cinco descritores:

- `desvio_padrao`: mede a variação dos níveis de intensidade dos pixels.
- `densidade_bordas`: representa a proporção de pixels identificados como bordas na ROI.
- `area_mascara`: representa a proporção de pixels brancos na máscara binária.
- `maior_componente`: representa a área do maior componente conexo, normalizada pela área da ROI.
- `num_componentes`: indica a quantidade de componentes conexos válidos.

O atributo `densidade_bordas` apresentou o melhor resultado na comparação realizada na M2.

### 4.3 Regra de classificação

A classificação principal da M2 utiliza o limiar 0,076 aplicado à densidade de bordas:

\[
\hat{y} =
\begin{cases}
1, & \text{se densidade\_bordas} \geq 0{,}076\\
0, & \text{se densidade\_bordas} < 0{,}076
\end{cases}
\]

Nesse caso, o valor 1 representa uma vaga ocupada e o valor 0 representa uma vaga livre.

### 4.4 Experimentos da M2

Foram realizados cinco experimentos controlados:

1. Comparação entre os cinco atributos extraídos.
2. Avaliação dos limiares de Canny e dos tamanhos do filtro Gaussiano.
3. Análise do efeito do CLAHE.
4. Comparação de configurações dos kernels morfológicos.
5. Avaliação da área mínima utilizada na filtragem de componentes conexos.

Na avaliação direta das 30 amostras, a configuração baseada em `densidade_bordas` apresentou 96,7% de acurácia, com seis verdadeiros positivos, um falso negativo, nenhum falso positivo e 23 verdadeiros negativos.

Na avaliação LOIO, o atributo apresentou 93,33% de acurácia e F1-Score de 0,8333.

### 4.5 Limitações identificadas na M2

O principal erro identificado ocorreu na imagem `2.png`, na vaga `vaga_05`, ocupada por um veículo escuro. A densidade de bordas calculada foi 0,0226, abaixo do limiar de classificação, fazendo com que a vaga fosse identificada incorretamente como livre.

Também foi analisada a imagem `4.png`, na qual a vaga livre `vaga_01` contém uma faixa diagonal de demarcação e, na borda direita, parte de um veículo branco estacionado fora das vagas avaliadas. Nesse caso, o desvio padrão aumentou (32,02), mas a densidade de bordas permaneceu baixa (0,0196), permitindo a classificação correta (ver Figura 4, na seção 6.5).

Essas situações motivaram a investigação de características adicionais na M3, principalmente atributos de cor e textura.

### 4.6 Baseline congelada e escopo da M3

Seguindo a orientação do professor — congelar o pipeline de classificação por descritores e escolher uma baseline simples, sem adicionar funcionalidades de interface que não contribuam para a avaliação —, o pipeline da M2 foi congelado como referência fixa para a comparação com a M3.

- **Fonte única dos parâmetros:** o limiar (0,076) e os parâmetros do pipeline estão registrados em `config/baseline_congelado.json`. O `pipeline.py`, o `experimentos.py` e o `interface.py` leem esses valores do arquivo, e o teste `tests/test_baseline_congelado.py` falha se algum deles for alterado.
- **Interface:** a interface Tkinter passou a exibir os parâmetros da baseline sem permitir editá-los e não recebeu novas funcionalidades. As métricas de avaliação foram movidas para `src/estacionamento/avaliacao.py`, de modo que o `pipeline.py` gera o `metricas.txt` mesmo sem a interface.
- **Limiar aparente e LOIO:** o limiar 0,076 foi escolhido com as 30 amostras, portanto o resultado direto (96,7%) é aparente. A comparação com a M3 usa o resultado LOIO da baseline.
- **Ajuste de escopo:** as tarefas T1 (ampliação do dataset), T3 (SVM/Random Forest), T4 (recalibração automática por homografia) e T5 (dashboard e exportação de relatórios na interface), previstas no `docs/relatorio_m2.md`, foram retiradas do escopo da M3. A avaliação continua com as 30 amostras (5 imagens × 6 vagas).

---

## 5. Desenvolvimento da M3

### 5.1 Objetivo da M3

A M3 teve como objetivo ampliar a representação visual das vagas, deixando de depender exclusivamente de uma característica relacionada à quantidade de bordas.

A proposta foi combinar informações estruturais, de cor e de textura para verificar se diferentes características poderiam melhorar a identificação de veículos em situações nas quais a densidade de bordas não fosse suficiente.

Para isso, foram implementados módulos específicos para extração de características, classificação por centroides, avaliação LOIO e experimentos de ablação.

### 5.2 Extração de características adicionais

O módulo `src/estacionamento/caracteristicas_m3.py` implementa a extração das características adicionais utilizadas na M3.

Ao todo, foram utilizadas nove características:

**Características estruturais:**

- `densidade_bordas`: proporção de pixels identificados como bordas.
- `desvio_padrao`: variação dos níveis de intensidade da imagem.

**Características de cor — HSV:**

- `hsv_media_saturacao`: média do canal de saturação.
- `hsv_desvio_saturacao`: desvio padrão do canal de saturação.
- `hsv_media_valor`: média do canal de valor.
- `hsv_desvio_valor`: desvio padrão do canal de valor.

O espaço HSV representa a cor por componentes de matiz, saturação e valor. Na M3, foram utilizadas características de saturação e valor para representar diferenças de aparência e intensidade nas regiões das vagas.

**Características de textura — GLCM:**

- `glcm_contraste`: representa diferenças de intensidade entre pixels vizinhos.
- `glcm_homogeneidade`: representa a proximidade dos valores de intensidade na matriz de coocorrência.
- `glcm_energia`: representa a uniformidade da distribuição de valores da matriz.

A GLCM (*Gray-Level Co-occurrence Matrix*) é utilizada para representar propriedades de textura de uma imagem por meio da relação entre níveis de cinza de pixels vizinhos.

A combinação dessas características permite analisar informações que não são representadas diretamente pela quantidade de bordas.

**Mudança em relação ao plano da M2:** o plano da M2 (tarefa T2 do `docs/relatorio_m2.md`) previa textura por GLCM e LBP (*Local Binary Patterns*). Na M3, a textura foi representada somente pela GLCM; o LBP não foi implementado. Com apenas 30 amostras e 7 vagas ocupadas, optou-se por um único descritor de textura para limitar o número de atributos do classificador e manter a ablação interpretável (cada grupo — estrutural, HSV e GLCM — é acrescentado separadamente).

### 5.3 Classificador baseado em centroides

O módulo `src/estacionamento/classificador_m3.py` implementa o classificador baseado em centroides.

O método utiliza as características extraídas das imagens para representar cada amostra em um espaço multidimensional.

O funcionamento pode ser resumido em quatro etapas:

1. As características das amostras de treinamento são organizadas em vetores.
2. Os valores são normalizados utilizando a média e o desvio padrão calculados no conjunto de treinamento.
3. São calculados os centroides das classes livre e ocupada.
4. Cada amostra de avaliação é associada à classe cujo centroide apresenta a menor distância euclidiana.

A distância euclidiana entre uma amostra \(x\) e um centroide \(c\), considerando \(n\) características, é calculada por:

\[
d(x,c)=\sqrt{\sum_{i=1}^{n}(x_i-c_i)^2}
\]

A previsão é realizada escolhendo o centroide com menor distância:

\[
\hat{y}=\arg\min_{c \in \{c_{\text{livre}},c_{\text{ocupada}}\}}d(x,c)
\]

A normalização é importante porque as características possuem escalas diferentes. Por exemplo, a densidade de bordas apresenta valores proporcionais, enquanto o desvio padrão possui outra escala numérica.

Na validação LOIO, a média e o desvio padrão utilizados na normalização são calculados somente com as amostras de treinamento de cada rodada.

### 5.4 Experimento LOIO da M3

O módulo `src/estacionamento/experimentos_m3.py` executa a avaliação do classificador utilizando o protocolo LOIO.

Em cada rodada, uma imagem é separada para avaliação e as outras quatro são utilizadas para treinamento.

O experimento gera arquivos com informações sobre:

- Características extraídas das amostras.
- Previsões realizadas pelo classificador.
- Quantidade de vagas livres e ocupadas por imagem.
- Métricas de avaliação.
- Configurações utilizadas na execução.

Além do classificador da M3, o experimento mantém uma comparação com o baseline da M2, permitindo avaliar as duas abordagens sob o mesmo protocolo.

### 5.5 Experimentos de ablação

O módulo `src/estacionamento/experimentos_ablacao_m3.py` foi desenvolvido para comparar diferentes combinações de características.

O experimento de ablação permite verificar o comportamento do classificador quando determinados grupos de atributos são adicionados ou retirados.

**Pergunta técnica da ablação:** *mantendo o mesmo classificador (centroides com normalização por rodada), os mesmos dados e o mesmo protocolo LOIO, acrescentar características de cor (HSV) ou de textura (GLCM) às características estruturais reduz os erros na classificação das vagas, em especial os falsos negativos de veículos escuros?*

Nessa comparação, a única variável que muda entre as configurações é o conjunto de atributos. Por isso, ela é a comparação controlada do projeto: as diferenças entre `estrutural`, `estrutural_hsv`, `estrutural_glcm` e `m3_completo` podem ser atribuídas aos grupos de características acrescentados.

Foram avaliadas quatro configurações:

| Configuração | Características utilizadas |
|---|---|
| `estrutural` | Densidade de bordas e desvio padrão |
| `estrutural_hsv` | Características estruturais e quatro características HSV |
| `estrutural_glcm` | Características estruturais e três características GLCM |
| `m3_completo` | Todas as nove características |

Todas as configurações foram avaliadas utilizando o mesmo protocolo LOIO, permitindo uma comparação entre os resultados.

O baseline M2 também foi incluído como referência. A comparação entre o baseline e as configurações da M3, porém, **compara sistemas**: mudam ao mesmo tempo o classificador (limiar → centroides) e os atributos (somente `densidade_bordas` → dois ou mais atributos). Ela indica qual sistema teve melhor desempenho neste conjunto, mas não isola a contribuição de cada mudança. Mesmo a configuração `estrutural`, a mais próxima do baseline, difere dele em dois pontos: acrescenta `desvio_padrao` e troca o limiar pelo classificador por centroides.

---

## 6. Resultados Experimentais da M3

### 6.1 Comparação geral

A avaliação de ablação foi realizada com cinco imagens e trinta amostras, utilizando o protocolo LOIO.

Os resultados obtidos foram:

| Configuração | Acurácia | Precisão | Revocação | F1-Score | Erros | MAE de contagem |
|---|---:|---:|---:|---:|---:|---:|
| Baseline M2 | **93,33%** | **100,00%** | 71,43% | **0,8333** | **2** | **0,4** |
| Estrutural | 86,67% | 66,67% | 85,71% | 0,7500 | 4 | 0,8 |
| Estrutural + HSV | 83,33% | 60,00% | 85,71% | 0,7059 | 5 | 1,0 |
| Estrutural + GLCM | 90,00% | 75,00% | **85,71%** | 0,8000 | 3 | 0,6 |
| M3 completo | 86,67% | 66,67% | 85,71% | 0,7500 | 4 | 0,8 |

A MAE de contagem representa o erro absoluto médio na quantidade de vagas ocupadas previstas por imagem.

### 6.2 Matrizes de confusão

Considerando a classe ocupada como positiva, os resultados das matrizes de confusão foram:

| Configuração | VP | FP | FN | VN |
|---|---:|---:|---:|---:|
| Baseline M2 | 5 | 0 | 2 | 23 |
| Estrutural | 6 | 3 | 1 | 20 |
| Estrutural + HSV | 6 | 4 | 1 | 19 |
| Estrutural + GLCM | 6 | 2 | 1 | 21 |
| M3 completo | 6 | 3 | 1 | 20 |

Onde:

- **VP:** vagas ocupadas corretamente identificadas como ocupadas.
- **FP:** vagas livres identificadas incorretamente como ocupadas.
- **FN:** vagas ocupadas identificadas incorretamente como livres.
- **VN:** vagas livres corretamente identificadas como livres.

As métricas foram calculadas a partir dessa matriz, somando as previsões das cinco rodadas LOIO (acurácia, precisão, revocação e F1 em `src/estacionamento/experimentos.py`, função `metricas`; MAE em `src/estacionamento/experimentos_ablacao_m3.py`, função `calcular_mae_contagem`):

| Métrica | Fórmula | O que indica |
|---|---|---|
| Acurácia | (VP + VN) / (VP + FP + FN + VN) | Fração de vagas classificadas corretamente |
| Precisão | VP / (VP + FP) | Das vagas previstas como ocupadas, quantas realmente estavam |
| Revocação | VP / (VP + FN) | Das vagas ocupadas, quantas foram detectadas |
| F1-Score | 2 · Precisão · Revocação / (Precisão + Revocação) | Equilíbrio entre precisão e revocação |
| MAE de contagem | média, entre as 5 imagens, de \|ocupadas reais − ocupadas previstas\| | Erro médio na contagem de vagas ocupadas por imagem |

A classe positiva é a vaga ocupada (1).

### 6.3 Análise dos resultados

O baseline da M2 apresentou o melhor resultado geral, alcançando 93,33% de acurácia, precisão de 100% e F1-Score de 0,8333.

Entre as configurações da M3, a combinação estrutural + GLCM apresentou o melhor desempenho, com 90% de acurácia e F1-Score de 0,8000.

Um resultado importante foi o aumento da revocação nas configurações da M3. Enquanto o baseline M2 identificou corretamente cinco das sete vagas ocupadas, as configurações da M3 identificaram seis das sete.

Entretanto, esse aumento veio acompanhado de mais falsos positivos. Ou seja, algumas vagas livres passaram a ser classificadas incorretamente como ocupadas.

A configuração estrutural + HSV apresentou o pior resultado entre as configurações avaliadas, com 83,33% de acurácia e cinco erros. Isso indica que a inclusão das características HSV, na forma utilizada neste experimento, não trouxe melhoria para a classificação.

A configuração estrutural + GLCM apresentou o melhor resultado entre as alternativas da M3. Ela teve menos falsos positivos do que as outras configurações da M3 e manteve a maior revocação alcançada pelo classificador.

A utilização de todas as nove características também não produziu uma melhoria em relação à configuração estrutural + GLCM. Portanto, adicionar mais características não significa necessariamente obter uma classificação melhor.

### 6.4 Análise dos erros

A análise das previsões permitiu identificar alguns comportamentos importantes:

- Na imagem `0.png`, a configuração estrutural + HSV apresentou um falso positivo na vaga `vaga_03`.
- Na imagem `1.png`, as vagas `vaga_02` e `vaga_03`, que estavam livres, foram classificadas incorretamente como ocupadas por todas as configurações da M3.
- Na mesma imagem, a vaga `vaga_05`, ocupada, foi identificada incorretamente pelo baseline M2, mas corretamente pelas configurações da M3.
- Na imagem `1.png`, a vaga `vaga_06` também apresentou falso positivo nas configurações estrutural, estrutural + HSV e M3 completo.
- Na imagem `2.png`, a vaga `vaga_05`, ocupada por um veículo escuro, continuou sendo classificada incorretamente como livre por todas as configurações.
- Nas imagens `3.png` e `4.png`, todas as configurações avaliadas realizaram as classificações corretamente.

Esses resultados mostram que a M3 conseguiu corrigir alguns casos que apresentavam dificuldade para o baseline, mas também introduziu novos erros em vagas livres.

### 6.5 Exemplos qualitativos de sucesso e falha

As figuras abaixo foram geradas pelo `pipeline.py` com a baseline congelada (`config/baseline_congelado.json`) e estão versionadas em `data/results/`. Cada painel intermediário mostra, da esquerda para a direita: o recorte da vaga (`roi`), a conversão para cinza, as bordas do Canny, o resultado da morfologia e os componentes conexos válidos. A decisão da baseline usa apenas a etapa `bordas`.

#### Visão geral da imagem `2.png`

![Imagem 2.png classificada pela baseline](../data/results/2_classificada.png)

*Figura 1 — `data/results/2_classificada.png`. Retângulo vermelho: vaga prevista como ocupada; verde: prevista como livre. As vagas `vaga_01` e `vaga_04` foram detectadas corretamente. A `vaga_05`, ocupada por um veículo escuro, aparece como livre: é o falso negativo da baseline.*

#### Falha: veículo escuro sobre asfalto escuro (`2.png`, `vaga_05`)

![Etapas da vaga_05 na imagem 2.png](../data/results/intermediarias/2_vaga_05_etapas.png)

*Figura 2 — `data/results/intermediarias/2_vaga_05_etapas.png`. Densidade de bordas = 0,0226 (limiar 0,076). Classe real: ocupada. Previsão: livre em todas as configurações (baseline e M3).*

A lataria escura tem contraste muito baixo com o pavimento. O Canny só encontra bordas nos faróis e no veículo da fileira seguinte, que aparece na parte inferior do recorte; o contorno do carro praticamente não gera bordas. As características de cor (HSV) e textura (GLCM) da M3 também não separaram esse caso. É a principal limitação do projeto.

#### Caso limítrofe corrigido pela M3 (`1.png`, `vaga_05`)

![Etapas da vaga_05 na imagem 1.png](../data/results/intermediarias/1_vaga_05_etapas.png)

*Figura 3 — `data/results/intermediarias/1_vaga_05_etapas.png`. Densidade de bordas = 0,0824. Classe real: ocupada. Na avaliação direta (limiar 0,076), a baseline acerta. No LOIO, ao retirar a `1.png`, o limiar calculado sobe para 0,0831 e a baseline erra; as quatro configurações da M3 acertam.*

Também é um veículo escuro, mas sobre pavimento claro e iluminado: o contorno do carro gera bordas nítidas. A comparação entre as Figuras 2 e 3 mostra que o fator decisivo para a baseline é o contraste entre veículo e pavimento, e não a cor do veículo em si. O acerto da M3 nesse caso vem de um valor muito próximo do limiar, e não da solução do problema de baixo contraste.

#### Sucesso: vaga livre com interferência na borda (`4.png`, `vaga_01`)

![Etapas da vaga_01 na imagem 4.png](../data/results/intermediarias/4_vaga_01_etapas.png)

*Figura 4 — `data/results/intermediarias/4_vaga_01_etapas.png`. Densidade de bordas = 0,0196; desvio-padrão = 32,02. Classe real: livre. Previsão: livre em todas as configurações.*

O recorte contém uma faixa diagonal clara de demarcação e, na borda direita, parte de um veículo branco estacionado fora das vagas avaliadas. Esses elementos elevam o desvio-padrão dos níveis de cinza, mas geram poucas bordas dentro da ROI, e a densidade de bordas fica bem abaixo do limiar. O caso mostra por que `densidade_bordas` foi preferida a `desvio_padrao` como atributo da baseline.

#### Separação entre as classes

![Dispersão entre desvio-padrão e densidade de bordas](../data/experimentos/dispersao_caracteristicas.png)

*Figura 5 — `data/experimentos/dispersao_caracteristicas.png`, gerada pelo `experimentos.py`. A linha tracejada é o limiar 0,076. O único ponto ocupado abaixo do limiar é a `2.png/vaga_05` (Figura 2). O ponto ocupado mais próximo da linha, logo acima dela, é a `1.png/vaga_05` (Figura 3), o que explica sua instabilidade no LOIO.*

---

## 7. Comparação entre M2 e M3

A comparação entre as etapas deve considerar os resultados obtidos pelo mesmo protocolo experimental.

Como explicado na seção 5.5, esta é uma **comparação entre sistemas**: classificador e atributos mudam ao mesmo tempo. A contribuição isolada dos grupos de atributos é medida pela ablação (seção 6), na qual o classificador é mantido fixo. Nela, acrescentar GLCM às características estruturais reduziu os erros de 4 para 3 (um falso positivo a menos), acrescentar HSV aumentou de 4 para 5 (um falso positivo a mais), e usar todas as características resultou nos mesmos 4 erros da configuração estrutural. Em nenhuma configuração o falso negativo do veículo escuro (`2.png/vaga_05`) foi corrigido, de modo que a resposta à pergunta da ablação é negativa para esse caso.

Na M2, a avaliação direta das trinta amostras apresentou 96,7% de acurácia. Entretanto, para comparar M2 e M3 de maneira equivalente, deve-se utilizar o resultado LOIO do baseline M2, que foi de 93,33%.

| Critério | M2 — Baseline | M3 — Melhor configuração |
|---|---|---|
| Método | Classificação por limiar | Classificação por centroides |
| Características | Densidade de bordas | Estruturais + GLCM |
| Acurácia LOIO | **93,33%** | 90,00% |
| Precisão | **100,00%** | 75,00% |
| Revocação | 71,43% | **85,71%** |
| F1-Score | **0,8333** | 0,8000 |
| Quantidade de erros | **2** | 3 |
| MAE de contagem | **0,4** | 0,6 |

A comparação demonstra que a M2 continuou apresentando o melhor desempenho geral nas métricas de acurácia, precisão, F1-Score, quantidade de erros e MAE de contagem.

Por outro lado, a melhor configuração da M3 apresentou maior revocação, identificando uma quantidade maior de vagas ocupadas.

Isso demonstra que a M3 trouxe uma abordagem mais completa de extração e classificação de características, mas os resultados experimentais não demonstraram superioridade geral em relação ao método da M2.

A combinação estrutural + GLCM foi a alternativa mais promissora entre as configurações multivariadas testadas.

---

## 8. Arquitetura e Organização do Projeto

O projeto foi organizado em módulos para separar as responsabilidades de leitura, delimitação, processamento, classificação, experimentação e interface.

Entre os principais arquivos utilizados na M2 e M3 estão:

| Arquivo | Responsabilidade |
|---|---|
| `src/estacionamento/leitor_imagens.py` | Leitura e validação das imagens |
| `src/estacionamento/delimitador_vagas.py` | Gerenciamento das coordenadas e extração das ROIs |
| `src/estacionamento/processamento.py` | Operações de processamento de imagens |
| `src/estacionamento/pipeline.py` | Execução do pipeline de classificação pela baseline congelada |
| `src/estacionamento/avaliacao.py` | Matriz de confusão, métricas e geração do `metricas.txt` |
| `src/estacionamento/experimentos.py` | Experimentos e avaliação da abordagem da M2 |
| `src/estacionamento/caracteristicas_m3.py` | Extração das características adicionais da M3 |
| `src/estacionamento/classificador_m3.py` | Classificador baseado em centroides |
| `src/estacionamento/experimentos_m3.py` | Avaliação LOIO do classificador M3 |
| `src/estacionamento/experimentos_ablacao_m3.py` | Comparação das configurações por ablação |
| `interface.py` | Interface gráfica do projeto (atalho com a baseline fixa, sem parâmetros editáveis) |
| `config/baseline_congelado.json` | Parâmetros e limiar congelados da baseline M2 |
| `annotations/vagas.json` | Coordenadas das vagas |
| `annotations/rotulos.csv` | Rótulos de referência |
| `tests/` | Testes automatizados |

Os resultados dos experimentos da M3 são armazenados em `data/experimentos/ablacao_m3/`, enquanto as execuções da M3 também possuem seus arquivos de resultados em `data/experimentos/m3_execucao/`.

---

## 9. Testes e Validação do Código

O projeto utiliza `pytest` para verificar o funcionamento dos módulos e reduzir erros durante o desenvolvimento.

Na M3, foram adicionados testes para a extração de características e para os experimentos de ablação.

Entre as verificações implementadas estão:

- Cálculo correto do erro médio de contagem por imagem.
- Rejeição de listas vazias no cálculo da MAE.
- Cálculo correto da matriz de confusão.
- Rejeição de listas com quantidades diferentes de rótulos e previsões.
- Rejeição de conjuntos de amostras vazios na avaliação LOIO.
- Separação correta das imagens de treinamento e avaliação.

Também foram adicionadas validações para impedir a execução de determinadas funções com entradas inválidas.

Ao final da execução da suíte de testes, foram obtidos:

**64 testes aprovados.**

Resultado registrado:

```text
64 passed in 2.03s
```

Esse resultado indica que os testes automatizados existentes foram executados com sucesso no ambiente utilizado durante a validação do projeto.

### 9.1 Como reproduzir os resultados

As instruções completas estão no [`README.md`](../README.md), nas seções **10. Instalação e Preparação do Ambiente** e **11. Instruções de Execução**. Em resumo, a partir da raiz do repositório:

```bash
pip install -r requirements.txt
pytest -q
python -m estacionamento.pipeline --input images/input --annotations annotations/vagas.json --labels annotations/rotulos.csv --output data/results
python -m estacionamento.experimentos --input images/input --annotations annotations/vagas.json --labels annotations/rotulos.csv --output data/experimentos
python -m estacionamento.experimentos_m3 --input images/input --annotations annotations/vagas.json --labels annotations/rotulos.csv --output data/experimentos/m3_execucao
python -m estacionamento.experimentos_ablacao_m3 --input images/input --annotations annotations/vagas.json --labels annotations/rotulos.csv --output data/experimentos/ablacao_m3
python -m estacionamento.processar_vagas --input images/input --annotations annotations/vagas.json --output images/output

```

| Resultado apresentado neste relatório | Arquivo gerado | Comando |
|---|---|---|
| Baseline M2 (matriz de confusão, métricas, figuras 1 a 4) | `data/results/metricas.txt`, `data/results/*.png` | `pipeline` |
| Experimentos E1 a E5, LOIO da M2 e Figura 5 | `data/experimentos/resultados_experimentos.md`, `dispersao_caracteristicas.png` | `experimentos` |
| Avaliação LOIO da M3 | `data/experimentos/m3_execucao/metricas_comparacao.json` | `experimentos_m3` |
| Ablação (seções 6.1 e 6.2) | `data/experimentos/ablacao_m3/metricas_ablacao.json` | `experimentos_ablacao_m3` |
| Delimitação das ROIs (seção 11.1) | `images/output/*_delimitada.png` | `processar_vagas` |

Os parâmetros de cada execução ficam registrados junto aos resultados (`parametros.json`, `configuracao_m3.json` e `configuracao_ablacao.json`), e os parâmetros da baseline vêm de `config/baseline_congelado.json`.

**Aleatoriedade:** não há etapas aleatórias no pipeline nem nos classificadores. O limiar da baseline é escolhido por busca exaustiva, e o classificador por centroides é determinístico; executar os comandos novamente produz os mesmos resultados. O único gerador aleatório do código (`np.random.default_rng(0)`, em `processamento.py`) apenas sorteia as cores usadas para desenhar os componentes conexos nos painéis, com semente fixa, e não afeta nenhuma métrica.

**Ambiente:** Python 3.10 ou superior e as versões fixadas em `requirements.txt`. Não há dependência de GPU nem de serviços externos.

---

## 10. Limitações e Trabalhos Futuros

Apesar dos resultados obtidos, o projeto ainda apresenta limitações.

A principal limitação está relacionada ao tamanho do conjunto de dados. Foram utilizadas apenas cinco imagens e trinta amostras, o que restringe a capacidade de avaliar o comportamento do sistema em diferentes estacionamentos, câmeras e condições ambientais.

Outra limitação é a dependência das coordenadas previamente delimitadas. Caso a câmera seja movimentada, as regiões de interesse podem precisar de uma nova calibração.

Os resultados da M3 também mostram que a inclusão de características adicionais não garante melhoria na classificação. A configuração completa apresentou resultado inferior à combinação estrutural + GLCM, demonstrando a necessidade de avaliar cuidadosamente a contribuição de cada atributo.

### 10.1 Ameaças à validade

Os resultados devem ser lidos considerando as seguintes ameaças, que limitam o alcance das conclusões:

- **Rótulos de referência produzidos pelo próprio grupo.** O `annotations/rotulos.csv` foi rotulado manualmente pela equipe, sem uma segunda anotação independente nem medida de concordância entre anotadores. Um rótulo incorreto alteraria diretamente as métricas, e em um conjunto de 30 amostras cada amostra tem peso grande.
- **Limiar ajustado nos mesmos dados avaliados.** O limiar 0,076 foi escolhido com as 30 amostras; por isso, o resultado direto (96,7% de acurácia) é aparente e otimista. A comparação com a M3 usa o resultado LOIO, mas os parâmetros do pipeline (blur, Canny, kernels e área mínima) também foram escolhidos nos experimentos da M2 com essas mesmas imagens, e não foram reajustados por rodada.
- **Imagens provavelmente não independentes.** As cinco imagens vêm da mesma câmera e foram escolhidas de forma que as mesmas coordenadas de vagas valessem para todas; as datas e os horários de captura não foram documentados. O LOIO separa uma imagem inteira por rodada, mas imagens da mesma câmera e de condições parecidas compartilham fundo, enquadramento e iluminação. Assim, o LOIO evita usar a mesma imagem no ajuste e na avaliação, mas não garante independência entre as rodadas nem mede a generalização para outras câmeras ou dias.
- **Seleção de configurações nos dados de avaliação.** Os cinco experimentos da M2 e as quatro configurações da ablação foram comparados usando as mesmas 30 amostras. Apontar a configuração estrutural + GLCM como "a mais promissora" é uma escolha feita sobre os próprios resultados de avaliação, e não sobre um conjunto separado.
- **Diferenças pequenas em números absolutos.** Com 30 amostras, um erro a mais ou a menos muda a acurácia em 3,33 pontos percentuais; com 7 vagas ocupadas, uma vaga ocupada muda a revocação em 14,3 pontos percentuais. A diferença entre a baseline (2 erros) e a melhor configuração da M3 (3 erros) é de uma única amostra e não permite afirmar que um método é superior ao outro.
- **Interferência de elementos fora da vaga.** Algumas ROIs incluem partes de veículos vizinhos ou da fileira seguinte (por exemplo, a `2.png/vaga_05` e a `4.png/vaga_01`, na seção 6.5). Esses elementos geram bordas e alteram as estatísticas de cor e textura sem relação com a ocupação da vaga.
- **Cobertura limitada de condições.** O conjunto não contém chuva, noite, oclusões fortes nem outros estacionamentos. A ausência de erros nessas situações não pode ser interpretada como robustez a elas.

### 10.2 Efeito do desbalanceamento entre as classes

O conjunto tem 7 vagas ocupadas e 23 livres (23,3% de ocupadas), e a distribuição por imagem também é desigual: `0.png` tem 1 vaga ocupada, `1.png` e `2.png` têm 3 cada, e `3.png` e `4.png` não têm nenhuma.

Esse desbalanceamento afeta a interpretação das métricas:

- **A acurácia sozinha engana.** Um classificador trivial que responde "livre" para todas as vagas acertaria 23 de 30 amostras (76,7% de acurácia), com revocação e F1 iguais a zero. Por isso, a acurácia da baseline (93,33% no LOIO) deve ser lida junto com a revocação (71,43%) e o F1 (0,8333), e a matriz de confusão é apresentada para todas as configurações.
- **A classe ocupada é a que tem menos evidência.** Com apenas 7 exemplos positivos, cada falso negativo pesa muito na revocação, e os resultados para a classe ocupada são os menos estáveis.
- **O critério de escolha do limiar favorece a classe majoritária.** O limiar da baseline é escolhido maximizando a acurácia nas imagens de treino de cada rodada. Como há mais vagas livres, esse critério tende a preferir limiares que preservam as livres, o que ajuda a explicar a precisão de 100% e a revocação menor.
- **O classificador por centroides não considera a proporção das classes.** Cada amostra é atribuída ao centroide mais próximo, independentemente de quantas amostras cada classe tem no treino. Isso tende a produzir mais previsões "ocupada" do que um critério que maximiza a acurácia, o que é uma explicação provável para a M3 ter revocação maior (85,71%) e mais falsos positivos.
- **Duas imagens não têm vagas ocupadas.** Nas rodadas LOIO em que `3.png` ou `4.png` são avaliadas, não existe nenhum positivo; essas rodadas só podem gerar verdadeiros negativos ou falsos positivos. Por esse motivo, as métricas são calculadas somando as previsões das cinco rodadas, e não pela média das métricas de cada rodada.

### 10.3 Trabalhos futuros

Como possibilidades de continuidade, destacam-se:

1. Ampliar o conjunto de imagens e amostras.
2. Avaliar outras condições de iluminação e clima.
3. Investigar novas combinações de características.
4. Comparar o classificador por centroides com outros classificadores.
5. Avaliar a solução em imagens de outras câmeras e estacionamentos.
6. Investigar formas de recalibração das regiões de interesse quando houver movimentação da câmera.

Essas possibilidades devem ser tratadas como trabalhos futuros, não como funcionalidades já implementadas.

---

## 11. Conclusão

O projeto permitiu desenvolver e avaliar uma solução de Processamento Digital de Imagens para classificação de vagas de estacionamento previamente delimitadas.

Na M2, foi implementado um pipeline baseado em processamento em escala de cinza, suavização Gaussiana, detecção de bordas Canny, operações morfológicas e extração de características. A densidade de bordas apresentou bons resultados e foi utilizada como base para a classificação por limiar.

Na M3, o projeto foi ampliado com características de cor HSV e textura GLCM, além de um classificador baseado em centroides e experimentos de ablação. Essa etapa permitiu investigar diferentes combinações de atributos e comparar os resultados com o método desenvolvido anteriormente.

Os experimentos mostraram que a configuração estrutural + GLCM foi a melhor alternativa entre as configurações da M3, alcançando 90% de acurácia e F1-Score de 0,8000. Apesar disso, o baseline da M2 apresentou o melhor resultado geral no protocolo LOIO, com 93,33% de acurácia e F1-Score de 0,8333.

A M3 conseguiu aumentar a revocação na identificação de vagas ocupadas, mas também apresentou mais falsos positivos. Portanto, os resultados indicam que as características adicionais trouxeram informações relevantes, porém sua combinação ainda precisa ser aprimorada.

É importante registrar que o caso que motivou a M3 não foi resolvido. A vaga `vaga_05` da imagem `2.png`, ocupada por um veículo escuro sobre asfalto escuro, continuou classificada como livre em todas as configurações, inclusive na baseline. A vaga ocupada que a M3 passou a identificar foi a `vaga_05` da imagem `1.png`, que é o caso de margem estreita do limiar: sua densidade de bordas (0,0824) fica muito próxima do limiar calculado na rodada LOIO sem essa imagem (0,0831). Assim, o ganho de revocação da M3 veio de um caso limítrofe, e não do problema de baixo contraste entre veículo e pavimento, que permanece como a principal limitação do projeto.

### 11.1 Atendimento aos objetivos

| Objetivo específico (seção 1.2) | Situação | Evidência |
|---|---|---|
| Delimitar regiões de interesse correspondentes às vagas | Atendido | `annotations/vagas.json` (6 vagas); `images/output/*_delimitada.png` |
| Implementar um pipeline de pré-processamento e segmentação | Atendido | `processamento.py` e `pipeline.py`; painéis em `data/results/intermediarias/` |
| Extrair características de bordas, intensidade, cor e textura | Atendido | 5 descritores da M2 e 9 da M3 (`caracteristicas_m3.py`); `data/results/caracteristicas.csv` |
| Implementar e comparar métodos de classificação | Atendido | Baseline por limiar e classificador por centroides; ablação nas seções 6.1 e 6.2 |
| Avaliar por métricas quantitativas e validação cruzada | Atendido, com caráter exploratório | Matriz de confusão, precisão, revocação, F1 e MAE com LOIO; 30 amostras de uma câmera (seção 10.1) |
| Investigar os erros e as limitações | Atendido | Seções 6.4, 6.5, 10.1 e 10.2 |
| Manter o código organizado, testável e documentado | Atendido | Módulos em `src/estacionamento/`, 64 testes em `tests/`, README e relatórios |

O objetivo de reduzir os falsos negativos de veículos escuros, que motivou a M3, **não foi atingido**: o caso `2.png/vaga_05` continuou errado em todas as configurações.

De forma geral, o desenvolvimento das duas etapas permitiu compreender melhor a aplicação de técnicas de PDI na identificação de vagas, desde o pré-processamento das imagens até a extração de características, classificação e avaliação quantitativa.

O projeto também reforçou a importância de utilizar protocolos experimentais adequados, testes automatizados e análise dos erros para avaliar a qualidade de uma solução computacional.

---

## 12. Contribuições Individuais dos Integrantes

As contribuições abaixo reúnem as atividades das etapas M2 e M3. Os arquivos citados servem como evidência de cada parte do trabalho, junto com o histórico de commits do repositório.

- **João Matheus de Oliveira Vieira:**
  - Participação na arquitetura do pipeline de PDI.
  - Desenvolvimento dos módulos de processamento, pipeline e delimitação das vagas (`processamento.py`, `pipeline.py`, `delimitador_vagas.py`).
  - Implementação de operações de Canny, morfologia e componentes conexos.
  - Na M3: integração das características da M3 ao pipeline de processamento e apoio à implementação e aos testes do classificador e dos experimentos (`classificador_m3.py`, `experimentos_m3.py`).

- **Maria Eduarda de Melo Honorato:**
  - Desenvolvimento do protocolo experimental da M2.
  - Participação nos experimentos comparativos e na análise dos resultados.
  - Rotulagem das amostras e análise dos erros.
  - Na M3: fusão de atributos, com a extração das características de cor (HSV) e textura (GLCM) e sua combinação com os descritores estruturais (`caracteristicas_m3.py`), os testes correspondentes (`test_caracteristicas_m3.py`) e a análise dos resultados da ablação.

- **Scheila Carolini da Silva Ceresa:**
  - Desenvolvimento e manutenção da interface gráfica do projeto (`interface.py`).
  - Organização do repositório e documentação técnica.
  - Configuração de dependências e apoio à reprodutibilidade (`requirements.txt`, `pytest.ini`).
  - Na M3: participação na implementação, validação e documentação dos experimentos (`experimentos_ablacao_m3.py`, `test_experimentos_ablacao_m3.py`).

- **Atividades realizadas em conjunto:**
  - Congelamento da baseline M2 conforme a orientação do professor (`config/baseline_congelado.json`, `tests/test_baseline_congelado.py`, `src/estacionamento/avaliacao.py`).
  - Revisão de coerência entre código, README e relatórios.
  - Redação do relatório final e preparação da apresentação.

---

## 13. Declaração de Uso de Inteligência Artificial Generativa

Conforme preconizado nas normas da disciplina, declara-se com transparência o uso de ferramentas de IA generativa no projeto:

| Ferramenta | Finalidade | Material produzido ou modificado | Procedimento de verificação |
|---|---|---|---|
| **Gemini** | Discussão de alternativas de PDI, auxílio na estruturação de testes unitários parametrizados e revisão de documentação Markdown. | Arquitetura dos arquivos de teste em `tests/`, formatação de tabelas Markdown e sugestões para a interface Tkinter. | A lógica foi inspecionada, revisada e validada em ambiente local por meio da execução dos 64 testes com `pytest` e dos scripts CLI. |
| **Claude Opus 5.5 (Anthropic), via claude.ai** | Revisão da coerência do projeto na M3: comparação entre código, README, relatórios, diagramas e resultados salvos à luz da orientação do professor (congelar o pipeline por descritores e manter uma baseline simples, sem novas funcionalidades de interface). Apoio na refatoração que retirou o cálculo das métricas de avaliação da interface, na junção da versão com a baseline congelada com a versão da M3 e na redação e revisão de trechos da documentação. | Criação de `src/estacionamento/avaliacao.py` (métricas e `metricas.txt` movidos de `interface.py`); ajustes em `interface.py` (parâmetros da baseline exibidos sem edição), `pipeline.py`, `experimentos.py` e `tests/test_baseline_congelado.py` (leitura do limiar em `config/baseline_congelado.json`); redação das seções 4.6, 6.5, 9.1, 10.1, 10.2 e 11.1 deste relatório, da pergunta técnica da ablação, da tabela de fórmulas das métricas e das seções "Estágio atual" e "Documentação" do README; revisão de descrições em `README.md`, `docs/relatorio_m2.md`, `docs/PROPOSTA.md`, `config/baseline_congelado.json` e `Diagramas/`. | As alterações foram revisadas pela equipe antes do commit. A suíte foi executada (64 testes aprovados) e o pipeline, os experimentos M2, a avaliação M3 e a ablação foram executados novamente, conferindo que as métricas e os arquivos em `data/` coincidem com os valores apresentados no README e no relatório. |

---

## 14. Referências Bibliográficas

1. CANNY, J. A computational approach to edge detection. **IEEE Transactions on Pattern Analysis and Machine Intelligence**, v. PAMI-8, n. 6, p. 679–698, 1986.

2. DE ALMEIDA, P. R. L.; OLIVEIRA, L. S.; BRITTO JR., A. S.; SILVA JR., E. J.; KOERICH, A. L. PKLot – A robust dataset for parking lot classification. **Expert Systems with Applications**, v. 42, n. 11, p. 4937–4949, 2015.

3. GONZALEZ, R. C.; WOODS, R. E. **Processamento Digital de Imagens**. 3. ed. São Paulo: Pearson Prentice Hall, 2010.

4. OPENCV. **OpenCV: Open Source Computer Vision Library**. Disponível em: https://docs.opencv.org/.

5. ZUIDERVELD, K. Contrast limited adaptive histogram equalization. In: HECKBERT, P. (Ed.). **Graphics Gems IV**. San Diego: Academic Press, 1994. p. 474–485.

6. HARALICK, R. M.; SHANMUGAM, K.; DINSTEIN, I. Textural features for image classification. **IEEE Transactions on Systems, Man, and Cybernetics**, v. SMC-3, n. 6, p. 610–621, 1973.
