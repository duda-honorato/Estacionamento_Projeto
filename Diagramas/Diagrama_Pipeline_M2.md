# Diagrama do Pipeline — Baseline congelado (M2)

```mermaid
flowchart LR
    A["Imagem PKLot (1280x720)"] --> B["Recorte de ROIs (vagas.json)"]
    B --> C["Escala de Cinza"]
    C --> D["Suavização Gaussiana (5x5)"]
    D --> E["Canny (50, 150)"]
    E --> F["densidade_bordas = pixels de borda / área da ROI"]
    F --> G{"densidade_bordas >= 0.076?"}
    G -- Sim --> H["Ocupada (1)"]
    G -- Não --> I["Livre (0)"]
    E -.-> M["Morfologia + Componentes Conexos<br/>(só para os descritores comparados nos experimentos)"]
```
