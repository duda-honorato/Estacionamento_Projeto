# Detecção de Vagas Disponíveis em Estacionamentos por Processamento Digital de Imagens

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![OpenCV](https://img.shields.io/badge/OpenCV-PDI-green.svg)](https://opencv.org/)
[![pytest](https://img.shields.io/badge/tests-64%20passed-success.svg)](https://pytest.org/)

Projeto Aplicado Longitudinal desenvolvido no curso de Ciência da Computação, na disciplina de **Processamento Digital de Imagens (PDI)** — período **2026-02**.

O projeto investiga técnicas clássicas de Processamento Digital de Imagens para identificar vagas de estacionamento livres ou ocupadas em imagens de uma câmera fixa. A evolução está organizada em três etapas: proposta inicial (M1), implementação e avaliação de uma baseline baseada em bordas (M2) e extensão experimental com características de cor e textura (M3).

**Estágio atual:** M3 concluída — baseline M2 congelada, características HSV e GLCM, classificador por centroides e ablação avaliados por LOIO.

### Documentação

| Documento | Conteúdo |
|---|---|
| [`docs/relatorio_m3.md`](docs/relatorio_m3.md) | **Relatório final (M2 + M3):** problema, método, protocolo, resultados, análise de erros, ameaças à validade, conclusão e instruções de reprodução |
| [`docs/relatorio_m2.md`](docs/relatorio_m2.md) | Relatório técnico entregue na M2 |
| [`docs/PROPOSTA.md`](docs/PROPOSTA.md) | Proposta técnica, escopo e parâmetros |
| [`docs/revisao_m1_plano_m2.md`](docs/revisao_m1_plano_m2.md) | Revisão da devolutiva da M1 e plano da M2 |
| [`Diagramas/`](Diagramas/) | Diagramas de pipeline e arquitetura (M1 e M2) |
| [Seção 11 — Instruções de Execução](#11-instruções-de-execução) | Comandos para reproduzir o pipeline, os experimentos e a ablação |

---

## 1. Contribuições Individuais dos Integrantes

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

## 2. Visão Geral e Contexto de Aplicação

Em centros urbanos, aeroportos, shopping centers e campi universitários, a busca por vagas de estacionamento pode gerar congestionamentos internos, aumento no consumo de combustível e emissão desnecessária de poluentes.

O objetivo deste projeto é desenvolver e avaliar uma solução em **Python e OpenCV** capaz de classificar vagas individuais como **livres (0)** ou **ocupadas (1)** a partir de imagens capturadas por uma câmera fixa de monitoramento.

**Entradas e saídas da solução:**

| | Arquivo | Descrição |
|---|---|---|
| **Entrada** | `images/input/*.png` | Imagens da câmera fixa (PKLot/PUCPR, 1280 × 720 pixels) |
| **Entrada** | `annotations/vagas.json` | Coordenadas das vagas (ROIs), delimitadas manualmente |
| **Entrada (avaliação)** | `annotations/rotulos.csv` | Rótulos de referência (livre/ocupada); usado só para calcular as métricas |
| **Saída** | `data/results/caracteristicas.csv` | Classe prevista (livre 0 / ocupada 1) e atributos de cada vaga |
| **Saída** | `data/results/*_classificada.png` | Imagens com as vagas marcadas (verde = livre, vermelho = ocupada) |
| **Saída** | `data/results/metricas.txt` e `data/experimentos/` | Matriz de confusão, métricas e resultados da M3/ablação |

A lista completa das saídas está na [seção 12](#12-saídas-geradas-pelo-projeto).

A solução utiliza técnicas clássicas de Processamento Digital de Imagens:

- **Pré-processamento:** conversão para escala de cinza e suavização gaussiana.
- **Segmentação:** detecção de bordas pelo algoritmo de Canny.
- **Morfologia matemática:** fechamento e abertura para tratar segmentos e ruídos.
- **Componentes conexos:** identificação e filtragem de regiões conectadas.
- **Extração de características:** descritores estruturais, de cor e de textura.
- **Classificação:** limiar experimental na baseline M2 e classificador baseado em centroides na M3.
- **Avaliação:** métricas quantitativas e validação cruzada Leave-One-Image-Out (LOIO).

---

## 3. Evolução Longitudinal do Projeto (M1 → M2 → M3)

### M1 — Proposta inicial

Na M1, foi apresentada uma proposta inicial em Java que previa a localização automática das vagas e sua classificação. A devolutiva da etapa destacou a necessidade de delimitar o escopo, fundamentar os parâmetros nas imagens e demonstrar a viabilidade com código e dados reais.

A revisão foi registrada em [`docs/revisao_m1_plano_m2.md`](docs/revisao_m1_plano_m2.md) e na proposta [`docs/PROPOSTA.md`](docs/PROPOSTA.md).

### M2 — Pipeline de processamento e baseline

Na M2, o projeto passou a utilizar Python e OpenCV. As principais decisões foram:

1. **Linguagem e ferramentas:** Python, OpenCV, NumPy, Matplotlib e pytest.
2. **Delimitação das vagas:** coordenadas manuais armazenadas em `annotations/vagas.json`.
3. **Rotulagem:** classes de referência registradas em `annotations/rotulos.csv`.
4. **Pipeline de PDI:** escala de cinza, filtro gaussiano, Canny, morfologia e componentes conexos.
5. **Descritores:** comparação de cinco atributos e seleção de `densidade_bordas`.
6. **Baseline:** classificação por limiar, com avaliação por matriz de confusão, métricas e protocolo LOIO.
7. **Interface e CLI:** execução por interface Tkinter ou por módulos de linha de comando.

### M3 — Características de cor e textura e comparação por ablação

A M3 ampliou a representação das vagas sem descartar a baseline congelada da M2. Foram implementadas características adicionais em HSV e GLCM, um classificador baseado em centroides e experimentos de ablação para comparar diferentes conjuntos de atributos.

A avaliação utiliza o protocolo LOIO: em cada rodada, uma imagem inteira é separada para avaliação e as demais são utilizadas no treinamento. A normalização das características é calculada somente com os dados de treinamento da rodada.

---

## 4. Conjunto de Imagens e Dados

O projeto utiliza um subconjunto do dataset acadêmico **PKLot**:

- **Referência:** DE ALMEIDA, P. R. L. et al. *PKLot – A robust dataset for parking lot classification*. Expert Systems with Applications, v. 42, n. 11, p. 4937–4949, 2015.
- **Subconjunto:** câmera fixa elevada da PUCPR, em Curitiba/PR.
- **Imagens:** cinco imagens (`0.png` a `4.png`), com resolução de 1280 × 720 pixels.
- **Regiões de interesse:** seis vagas de uma mesma fileira (`vaga_01` a `vaga_06`).
- **Total:** 30 amostras (5 imagens × 6 vagas).
- **Ground truth:** 7 vagas ocupadas e 23 vagas livres, conforme `annotations/rotulos.csv`.

As coordenadas das regiões de interesse são armazenadas em `annotations/vagas.json`. A mesma divisão de imagens e amostras é utilizada para comparar os métodos nas avaliações descritas neste README.

---

## 5. Pipeline de Processamento Digital de Imagens — M2

O pipeline da baseline M2 segue este fluxo:

```mermaid
flowchart LR
    A["Imagem PKLot"] --> B["Recorte das ROIs"]
    B --> C["Escala de cinza"]
    C --> D["Filtro gaussiano 5x5"]
    D --> E["Canny 50/150"]
    E --> F["densidade_bordas = pixels de borda / área da ROI"]
    F --> G{"densidade_bordas >= 0.076?"}
    G -- Sim --> H["Ocupada (1)"]
    G -- Não --> I["Livre (0)"]
    E -.-> M["Morfologia + componentes conexos<br/>(só para os descritores comparados nos experimentos)"]
```

### 5.1 Etapas do processamento

1. **Recorte da ROI:** as coordenadas armazenadas no JSON delimitam cada vaga.
2. **Conversão para tons de cinza:** conversão da imagem para uma representação de intensidade.
3. **Filtro gaussiano:** suavização com kernel 5 × 5.
4. **Canny:** detecção de bordas com limiares 50 e 150.
5. **Morfologia matemática:**
   - Fechamento elíptico 5 × 5 para conectar segmentos próximos.
   - Abertura elíptica 3 × 3 para reduzir ruídos isolados.
6. **Componentes conexos:** conectividade 8 e descarte de componentes com área inferior a 20 pixels.
7. **Extração dos cinco descritores M2:**
   - `densidade_bordas`: proporção de pixels de borda na ROI.
   - `area_mascara`: proporção de pixels ativos após a morfologia.
   - `desvio_padrao`: desvio-padrão dos níveis de cinza.
   - `maior_componente`: área do maior componente conexo normalizada pela área da ROI.
   - `num_componentes`: quantidade de componentes conexos válidos.
8. **Classificação:** quando `densidade_bordas >= 0.076`, a vaga é classificada como ocupada (1); caso contrário, como livre (0).

A `densidade_bordas` é calculada diretamente sobre as bordas do Canny. Por isso, a morfologia e os componentes conexos não influenciam a decisão da baseline: eles só produzem os descritores `area_mascara`, `maior_componente` e `num_componentes`, usados na comparação dos experimentos.

### 5.2 Baseline congelada

A partir da M3, a baseline M2 é mantida como referência fixa para comparação. Seus parâmetros estão registrados em `config/baseline_congelado.json` e são verificados por `tests/test_baseline_congelado.py`. A versão congelada é identificada pela tag `m2-baseline`.

- **Regra:** cinza → blur 5 × 5 → Canny 50/150 → `densidade_bordas >= 0,076` indica vaga ocupada.
- **Parâmetros registrados:** blur 5 × 5, Canny 50/150, fechamento 5 × 5, abertura 3 × 3 e área mínima de componente de 20 pixels (os três últimos afetam apenas os descritores comparados nos experimentos).
- **Fonte única:** `pipeline.py`, `experimentos.py` e `interface.py` leem o limiar e os parâmetros de `config/baseline_congelado.json`; a interface exibe esses valores, mas não permite editá-los.
- **Avaliação:** o limiar 0,076 foi escolhido nas 30 amostras, então o resultado direto é aparente (otimista). Na validação LOIO, o limiar é calibrado somente com as imagens de treinamento e aplicado à imagem separada para avaliação.
- **Escopo (orientação do professor):** o pipeline de classificação por descritores da M2 foi congelado como baseline. As tarefas T1 (ampliação do dataset), T3 (SVM/Random Forest), T4 (recalibração automática por homografia) e T5 (dashboard e exportação de relatórios na interface), listadas no `docs/relatorio_m2.md`, foram retiradas do escopo. A interface não recebe novas funcionalidades.
- **Finalidade:** permitir uma comparação controlada entre a abordagem M2 e as configurações desenvolvidas na M3.

---

## 6. Desenvolvimento da M3

A M3 acrescenta informações de cor e textura às características estruturais utilizadas na M2.

### 6.1 Características utilizadas

O conjunto M3 contém nove características:

| Grupo | Característica | Descrição |
|---|---|---|
| Estrutural | `densidade_bordas` | Proporção de pixels de borda na região da vaga. |
| Estrutural | `desvio_padrao` | Variação dos níveis de intensidade da região. |
| Cor HSV | `hsv_media_saturacao` | Média da saturação no espaço HSV. |
| Cor HSV | `hsv_desvio_saturacao` | Desvio-padrão da saturação no espaço HSV. |
| Cor HSV | `hsv_media_valor` | Média do canal de valor no espaço HSV. |
| Cor HSV | `hsv_desvio_valor` | Desvio-padrão do canal de valor no espaço HSV. |
| Textura GLCM | `glcm_contraste` | Mede diferenças de intensidade entre pixels vizinhos. |
| Textura GLCM | `glcm_homogeneidade` | Representa a proximidade dos elementos da matriz em relação à diagonal. |
| Textura GLCM | `glcm_energia` | Representa a uniformidade da distribuição de níveis de cinza. |

### 6.2 Classificador baseado em centroides

O classificador M3 utiliza centroides das classes livre e ocupada. As características são normalizadas utilizando média e desvio-padrão calculados a partir do conjunto de treinamento da rodada. Em seguida, a amostra é comparada aos centroides por distância Euclidiana e associada à classe cujo centro está mais próximo.

Esse procedimento é repetido em cada rodada LOIO, evitando utilizar a imagem de avaliação no cálculo da normalização e dos centroides.

### 6.3 Experimentos de ablação

O módulo `experimentos_ablacao_m3.py` compara quatro configurações de atributos M3 com a baseline M2:

| Configuração | Características utilizadas |
|---|---|
| `estrutural` | `densidade_bordas` e `desvio_padrao`. |
| `estrutural_hsv` | Características estruturais e as quatro características HSV. |
| `estrutural_glcm` | Características estruturais e as três características GLCM. |
| `m3_completo` | Todas as nove características estruturais, HSV e GLCM. |

**Pergunta técnica:** mantendo o mesmo classificador, os mesmos dados e o mesmo protocolo LOIO, acrescentar características de cor (HSV) ou de textura (GLCM) às características estruturais reduz os erros, em especial os falsos negativos de veículos escuros?

Como só o conjunto de atributos muda entre as quatro configurações, a ablação é a comparação controlada do projeto. Já a comparação entre a baseline M2 e as configurações M3 compara sistemas: mudam ao mesmo tempo o classificador (limiar → centroides) e os atributos, então ela não isola a contribuição de cada mudança.

O plano da M2 previa textura por GLCM e LBP; na M3, apenas a GLCM foi implementada, para limitar o número de atributos diante das 30 amostras disponíveis.

### 6.4 Organização dos módulos M3

| Arquivo | Responsabilidade |
|---|---|
| `src/estacionamento/caracteristicas_m3.py` | Cálculo das características estruturais, HSV e GLCM. |
| `src/estacionamento/classificador_m3.py` | Normalização e classificação baseada em centroides. |
| `src/estacionamento/experimentos_m3.py` | Execução da avaliação M3 pelo protocolo LOIO e geração dos resultados. |
| `src/estacionamento/experimentos_ablacao_m3.py` | Comparação das configurações de ablação e da baseline M2. |
| `src/estacionamento/processamento.py` | Integração das operações e extração de características do projeto. |

---

## 7. Resultados Experimentais da M2

### 7.1 Resultado direto da baseline

Na avaliação direta das 30 amostras, a configuração `densidade_bordas >= 0.076` obteve a seguinte matriz de confusão:

| Condição real | Prevista ocupada | Prevista livre | Total |
|---|---:|---:|---:|
| Real ocupada | VP = 6 | FN = 1 | 7 |
| Real livre | FP = 0 | VN = 23 | 23 |
| **Total** | **6** | **24** | **30** |

| Métrica | Resultado |
|---|---:|
| Acurácia | 96,7% |
| Precisão | 100,0% |
| Revocação | 85,7% |
| Especificidade | 100,0% |
| F1-Score | 92,3% |

### 7.2 Validação LOIO da baseline

Na avaliação LOIO da baseline, os resultados foram:

- **Acurácia:** 93,33%.
- **F1-Score:** 83,33%.
- **Erros:** 2 de 30 amostras.

Os resultados LOIO devem ser distinguidos da avaliação direta, pois o protocolo LOIO separa uma imagem inteira para avaliação em cada rodada.

### 7.3 Comparação dos descritores M2

A comparação experimental da M2 selecionou `densidade_bordas` como o descritor principal. Na avaliação aparente, ele obteve 96,67% de acurácia e F1 de 0,9231. Na avaliação LOIO, obteve 93,33% de acurácia e F1 de 0,8333.

Os demais descritores avaliados foram `area_mascara`, `desvio_padrao`, `maior_componente` e `num_componentes`.

### 7.4 Casos de erro e condições difíceis

- **Falso negativo:** na imagem `2.png`, vaga `vaga_05`, um veículo escuro apresentou densidade de bordas de 0,0226, abaixo do limiar 0,076, e foi classificado como livre.
- **Margem estreita do limiar (LOIO):** a maior densidade entre as vagas livres é 0,0704 e a menor entre as ocupadas detectadas é 0,0824. Ao retirar a imagem `1.png`, o limiar calculado sobe para 0,0831 e a `vaga_05` dessa imagem (0,0824) passa a ser classificada como livre. Esse é o segundo erro do LOIO.
- **Interferência na borda da vaga:** na imagem `4.png`, vaga `vaga_01`, a região livre contém uma faixa diagonal de demarcação e, na borda direita, parte de um veículo branco estacionado fora das vagas avaliadas. Esses elementos elevaram o desvio-padrão para 32,02, mas a densidade de bordas permaneceu baixa (0,0196), permitindo a classificação correta como livre.

---

## 8. Resultados Experimentais da M3 — Ablação LOIO

Os resultados abaixo correspondem ao arquivo `metricas_ablacao.json`, gerado pelo experimento de ablação M3. O protocolo utilizou cinco imagens e 30 amostras, separando uma imagem inteira para avaliação em cada rodada.

### 8.1 Comparação geral

| Configuração | Acurácia | Precisão | Revocação | F1-Score | Erros | MAE da contagem por imagem |
|---|---:|---:|---:|---:|---:|---:|
| **Baseline M2** | **93,33%** | **100,00%** | 71,43% | **83,33%** | **2** | **0,4** |
| Estrutural | 86,67% | 66,67% | 85,71% | 75,00% | 4 | 0,8 |
| Estrutural + HSV | 83,33% | 60,00% | 85,71% | 70,59% | 5 | 1,0 |
| **Estrutural + GLCM** | **90,00%** | 75,00% | **85,71%** | **80,00%** | **3** | **0,6** |
| M3 completo | 86,67% | 66,67% | 85,71% | 75,00% | 4 | 0,8 |

A MAE apresentada corresponde ao erro absoluto médio da contagem de vagas por imagem. Quanto menor o valor, menor a diferença média entre a quantidade real e a quantidade prevista de vagas ocupadas.

### 8.2 Matrizes de confusão

| Configuração | VP | FP | FN | VN |
|---|---:|---:|---:|---:|
| Baseline M2 | 5 | 0 | 2 | 23 |
| Estrutural | 6 | 3 | 1 | 20 |
| Estrutural + HSV | 6 | 4 | 1 | 19 |
| Estrutural + GLCM | 6 | 2 | 1 | 21 |
| M3 completo | 6 | 3 | 1 | 20 |

### 8.3 Interpretação dos resultados

A baseline M2 apresentou o melhor resultado geral, com 93,33% de acurácia, 100% de precisão, F1 de 83,33% e dois erros. Entre as configurações M3, a combinação estrutural + GLCM obteve o melhor resultado, com 90% de acurácia, F1 de 80% e três erros.

As configurações M3 apresentaram revocação de 85,71%, superior aos 71,43% da baseline na avaliação LOIO. Isso significa que as configurações M3 identificaram seis das sete vagas ocupadas, enquanto a baseline identificou cinco. Entretanto, as configurações M3 também produziram falsos positivos, reduzindo a precisão.

A inclusão das características HSV não melhorou o resultado neste conjunto de amostras. A configuração estrutural + HSV apresentou 83,33% de acurácia e cinco erros. A configuração completa também não superou a baseline. Portanto, os experimentos não demonstraram que a inclusão de todas as características M3 produz necessariamente uma classificação melhor.

### 8.4 Análise dos erros por imagem

- **Imagem `0.png`:** a configuração estrutural + HSV classificou incorretamente a vaga livre `vaga_03` como ocupada. As demais configurações avaliadas acertaram as vagas dessa imagem.
- **Imagem `1.png`:** as vagas livres `vaga_02` e `vaga_03` foram classificadas incorretamente como ocupadas por todas as configurações M3. A vaga ocupada `vaga_05`, que foi um falso negativo da baseline, foi identificada pelas configurações M3. A vaga livre `vaga_06` foi um falso positivo nas configurações estrutural, estrutural + HSV e M3 completo; a baseline e a configuração estrutural + GLCM acertaram essa vaga.
- **Imagem `2.png`:** a vaga ocupada `vaga_05` permaneceu como falso negativo em todas as configurações avaliadas.
- **Imagens `3.png` e `4.png`:** todas as configurações classificaram corretamente as amostras.

### 8.5 Conclusão da ablação

A configuração estrutural + GLCM foi a alternativa M3 mais promissora entre as testadas, mas não superou a baseline M2 em acurácia, precisão, F1 ou quantidade de erros. A M3 aumentou a revocação, reduzindo falsos negativos, porém introduziu falsos positivos. Com o conjunto atual de 30 amostras, não é possível afirmar que a combinação de todas as características seja superior. Os resultados indicam a necessidade de ampliar e diversificar a base de imagens antes de generalizar as conclusões.

---

## 9. Estrutura do Repositório

A estrutura abaixo destaca os arquivos e diretórios utilizados nas etapas M1, M2 e M3. Os diretórios de resultados são preenchidos pelos experimentos quando executados.

```text
Estacionamento_Projeto/
├── README.md
├── pytest.ini
├── requirements.txt
├── .gitignore
├── interface.py                         # Atalho Tkinter (baseline fixo, não editável)
├── annotations/
│   ├── vagas.json
│   └── rotulos.csv
├── config/
│   └── baseline_congelado.json          # Fonte única dos parâmetros e do limiar da baseline
├── data/
│   ├── experimentos/                    # Experimentos M2 (E1 a E5 e LOIO)
│   │   ├── m3_execucao/                 # Resultados da avaliação M3
│   │   └── ablacao_m3/                  # Resultados da ablação M3
│   └── results/                         # Saídas do pipeline (inclui metricas.txt)
├── Diagramas/
│   ├── Diagrama_Arquitetura_M1.md
│   ├── Diagrama_Arquitetura_M2.md
│   ├── Diagrama_Pipeline_M1.jpg
│   └── Diagrama_Pipeline_M2.md
├── docs/
│   ├── PROPOSTA.md
│   ├── revisao_m1_plano_m2.md
│   ├── relatorio_m2.md                  # Relatório entregue na M2
│   └── relatorio_m3.md                  # Relatório consolidado M2 + M3
├── images/
│   ├── input/                           # Imagens PKLot (0.png a 4.png)
│   └── output/                          # Recortes e imagens delimitadas
├── src/
│   └── estacionamento/
│       ├── __init__.py
│       ├── __main__.py
│       ├── leitor_imagens.py
│       ├── delimitador_vagas.py
│       ├── anotar_vagas.py
│       ├── processar_vagas.py
│       ├── rotular_vagas.py
│       ├── processamento.py
│       ├── pipeline.py                  # Pipeline e classificação pela baseline congelada
│       ├── avaliacao.py                 # Matriz de confusão, métricas e metricas.txt
│       ├── experimentos.py
│       ├── caracteristicas_m3.py
│       ├── classificador_m3.py
│       ├── experimentos_m3.py
│       └── experimentos_ablacao_m3.py
└── tests/                               # 64 testes automatizados (pytest)
    ├── test_leitor_imagens.py
    ├── test_delimitador_vagas.py
    ├── test_processamento.py
    ├── test_pipeline.py
    ├── test_experimentos_e_metricas.py
    ├── test_baseline_congelado.py
    ├── test_caracteristicas_m3.py
    └── test_experimentos_ablacao_m3.py
```

---

## 10. Instalação e Preparação do Ambiente

### Requisitos

- Python 3.10 ou superior.
- Git.
- Sistema operacional Windows, Linux ou macOS.

### 10.1 Clonar o repositório

```bash
git clone https://github.com/duda-honorato/Estacionamento_Projeto.git
cd Estacionamento_Projeto
```

### 10.2 Criar e ativar o ambiente virtual

**Windows — PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear a ativação do ambiente, pode-se utilizar o Prompt de Comando:

```cmd
.venv\Scripts\activate.bat
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 10.3 Instalar as dependências

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

## 11. Instruções de Execução

Todos os comandos desta seção devem ser executados a partir da **pasta raiz do repositório**, onde estão `README.md`, `pytest.ini` e `requirements.txt`.

Como o pacote `estacionamento` fica dentro de `src/`, antes de executar os módulos com `python -m` é preciso adicionar essa pasta ao caminho do Python. O comando vale para o terminal aberto e deve ser repetido ao abrir um novo terminal:

**Windows — PowerShell:**

```powershell
$env:PYTHONPATH = "src"
```

**Windows — Prompt de Comando:**

```cmd
set PYTHONPATH=src
```

**Linux / macOS:**

```bash
export PYTHONPATH=src
```

O `pytest` não precisa desse passo, pois o `pytest.ini` já inclui `src` no caminho.

### 11.1 Executar a interface gráfica

```bash
python interface.py
```

A interface Tkinter é um atalho para rodar os testes, o pipeline e os experimentos M2 com a baseline congelada; os parâmetros aparecem na tela, mas não são editáveis. A execução dos módulos pela linha de comando também é possível, conforme os exemplos a seguir.

### 11.2 Executar os testes automatizados

```bash
pytest -v
```

Na última execução registrada durante o desenvolvimento da M3, a suíte apresentou **64 testes aprovados**.

### 11.3 Executar o pipeline da baseline M2

```bash
python -m estacionamento.pipeline --input images/input --annotations annotations/vagas.json --labels annotations/rotulos.csv --output data/results --atributo densidade_bordas --limiar 0.076
```

### 11.4 Executar os experimentos comparativos M2

```bash
python -m estacionamento.experimentos --input images/input --annotations annotations/vagas.json --labels annotations/rotulos.csv --output data/experimentos
```

### 11.5 Executar os experimentos M3

```bash
python -m estacionamento.experimentos_m3 --input images/input --annotations annotations/vagas.json --labels annotations/rotulos.csv --output data/experimentos/m3_execucao
```

Esse experimento executa a avaliação M3 pelo protocolo LOIO e gera os arquivos de características, previsões e métricas correspondentes.

### 11.6 Executar a ablação M3

```bash
python -m estacionamento.experimentos_ablacao_m3 --input images/input --annotations annotations/vagas.json --labels annotations/rotulos.csv --output data/experimentos/ablacao_m3
```

O experimento compara a baseline M2 com as quatro configurações M3 (`estrutural`, `estrutural_hsv`, `estrutural_glcm` e `m3_completo`).

O arquivo principal de métricas é:

```text
data/experimentos/ablacao_m3/metricas_ablacao.json
```

Para consultar o resultado no PowerShell:

```powershell
Get-Content .\data\experimentos\ablacao_m3\metricas_ablacao.json
```

### 11.7 Gerar recortes e imagens delimitadas

```bash
python -m estacionamento.processar_vagas --input images/input --annotations annotations/vagas.json --output images/output
```

### 11.8 Delimitar novas vagas

Exemplo de execução da ferramenta interativa de anotação:

```bash
python -m estacionamento.anotar_vagas --input images/input/3.png --annotations annotations/vagas.json --output images/output --quantidade 6
```

---

## 12. Saídas Geradas pelo Projeto

Os arquivos gerados dependem do módulo executado e do diretório informado em `--output`.

### 12.1 Saídas do pipeline M2

Em `data/results/`, o pipeline pode gerar:

- `caracteristicas.csv`: atributos calculados por vaga, rótulo real e classe prevista.
- `parametros.json`: parâmetros utilizados na execução.
- Imagens classificadas: imagens de entrada anotadas com a classificação das vagas.
- `intermediarias/`: imagens das etapas intermediárias do processamento.
- `metricas.txt`: matriz de confusão e métricas da avaliação.

### 12.2 Saídas dos experimentos M3

Os experimentos M3 registram os dados utilizados na avaliação, as previsões e as métricas calculadas. O diretório exato depende do caminho passado ao argumento `--output`.

### 12.3 Saídas da ablação M3

Em `data/experimentos/ablacao_m3/`, são armazenados os resultados da comparação entre a baseline e as configurações M3. O arquivo `metricas_ablacao.json` reúne as métricas consolidadas utilizadas na tabela deste README.

---

## 12. Saídas Geradas pelo Projeto

Os arquivos gerados dependem do módulo executado e do diretório informado em `--output`.

### 12.1 Saídas do pipeline M2

Em `data/results/`, o pipeline pode gerar:

- `caracteristicas.csv`: atributos calculados por vaga, rótulo real e classe prevista.
- `parametros.json`: parâmetros utilizados na execução.
- Imagens classificadas: imagens de entrada anotadas com a classificação das vagas.
- `intermediarias/`: imagens das etapas intermediárias do processamento.
- `metricas.txt`: matriz de confusão e métricas da avaliação.

### 12.2 Saídas dos experimentos M3

Os experimentos M3 registram os dados utilizados na avaliação, as previsões e as métricas calculadas. O diretório exato depende do caminho passado ao argumento `--output`.

### 12.3 Saídas da ablação M3

Em `data/experimentos/ablacao_m3/`, são armazenados os resultados da comparação entre a baseline e as configurações M3. O arquivo `metricas_ablacao.json` reúne as métricas consolidadas utilizadas na tabela deste README.

---

## 13. Limitações Conhecidas e Trabalhos Futuros

- **Quantidade de amostras:** a avaliação utiliza cinco imagens e 30 amostras. Os resultados são válidos para o conjunto experimental utilizado, mas não permitem afirmar desempenho equivalente em qualquer estacionamento.
- **Veículos escuros sobre asfalto escuro:** o baixo contraste pode dificultar a identificação por bordas e permaneceu como caso de erro na vaga `vaga_05` da imagem `2.png`.
- **Falsos positivos na M3:** as características adicionais aumentaram a revocação, mas algumas configurações também classificaram vagas livres como ocupadas.
- **Variação de iluminação:** sombras e reflexos podem alterar as características de cor, intensidade e textura.
- **Câmera fixa:** as coordenadas das ROIs dependem do enquadramento da câmera. Um deslocamento exige revisar as delimitações.
- **Oclusões e enquadramento:** árvores, postes, veículos parcialmente visíveis ou veículos fora das delimitações podem afetar a classificação.

Como continuidade, recomenda-se ampliar o conjunto de imagens, incluir condições ambientais mais variadas e repetir a avaliação com mais amostras. Também é possível investigar outros descritores e classificadores, mantendo uma separação rigorosa entre treinamento e avaliação.

---

## 14. Vídeos do Projeto

- **M1 — Apresentação da proposta:** [https://youtu.be/5l5vSYWoiJw](https://youtu.be/5l5vSYWoiJw)
- **M2 — Demonstração da implementação e resultados:** [https://youtu.be/Jp9i_GVVrVQ](https://youtu.be/Jp9i_GVVrVQ)
- **M3 — Apresentação final:** [https://youtu.be/QTrZI7WKExQ](https://youtu.be/QTrZI7WKExQ).

---

## 15. Uso Ético e Declarado de Inteligência Artificial Generativa

Conforme determinado nas diretrizes da disciplina, declara-se com transparência o uso de ferramentas de IA generativa no desenvolvimento do projeto:

| Ferramenta | Finalidade | Material produzido ou modificado | Procedimento de verificação |
|---|---|---|---|
| **Gemini** | Discussão de alternativas de PDI, auxílio na estruturação de testes unitários parametrizados e revisão de documentação Markdown. | Arquitetura dos arquivos de teste em `tests/`, formatação de tabelas Markdown e sugestões para a interface Tkinter. | A lógica foi inspecionada, revisada e validada em ambiente local por meio da execução dos 64 testes com `pytest` e dos scripts CLI. |
| **Claude Opus 5.5 (Anthropic), via claude.ai** | Revisão da coerência do projeto na M3: comparação entre código, README, relatórios, diagramas e resultados salvos à luz da orientação do professor (congelar o pipeline por descritores e manter uma baseline simples, sem novas funcionalidades de interface). Apoio na refatoração que retirou o cálculo das métricas de avaliação da interface, na junção da versão com a baseline congelada com a versão da M3 e na redação e revisão de trechos da documentação. | Criação de `src/estacionamento/avaliacao.py` (métricas e `metricas.txt` movidos de `interface.py`); ajustes em `interface.py` (parâmetros da baseline exibidos sem edição), `pipeline.py`, `experimentos.py` e `tests/test_baseline_congelado.py` (leitura do limiar em `config/baseline_congelado.json`); redação das seções 4.6, 6.5, 9.1, 10.1, 10.2 e 11.1 de `docs/relatorio_m3.md`, da pergunta técnica da ablação, da tabela de fórmulas das métricas e das seções "Estágio atual" e "Documentação" do README; revisão de descrições em `README.md`, `docs/relatorio_m2.md`, `docs/PROPOSTA.md`, `config/baseline_congelado.json` e `Diagramas/`. | As alterações foram revisadas pela equipe antes do commit. A suíte foi executada (64 testes aprovados) e o pipeline, os experimentos M2, a avaliação M3 e a ablação foram executados novamente, conferindo que as métricas e os arquivos em `data/` coincidem com os valores apresentados no README e no relatório. |

---

## 16. Referências Bibliográficas

1. CANNY, J. A computational approach to edge detection. **IEEE Transactions on Pattern Analysis and Machine Intelligence**, v. PAMI-8, n. 6, p. 679–698, 1986.
2. DE ALMEIDA, P. R. L.; OLIVEIRA, L. S.; BRITTO JR., A. S.; SILVA JR., E. J.; KOERICH, A. L. PKLot – A robust dataset for parking lot classification. **Expert Systems with Applications**, v. 42, n. 11, p. 4937–4949, 2015.
3. GONZALEZ, R. C.; WOODS, R. E. **Processamento Digital de Imagens**. 3. ed. São Paulo: Pearson Prentice Hall, 2010.
4. OPENCV. **OpenCV Documentation**. Disponível em: <https://docs.opencv.org/>.
5. HARALICK, R. M.; SHANMUGAM, K.; DINSTEIN, I. Textural features for image classification. **IEEE Transactions on Systems, Man, and Cybernetics**, v. SMC-3, n. 6, p. 610–621, 1973.
6. ZUIDERVELD, K. Contrast limited adaptive histogram equalization. In: HECKBERT, P. (Ed.). **Graphics Gems IV**. San Diego: Academic Press, 1994. p. 474–485.
