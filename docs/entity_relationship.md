# Entity Relationship Diagram

```mermaid
erDiagram
    CLIENTES ||--o{ ENTREGAS : solicita
    VEICULOS ||--o{ VIAGENS : realiza
    MOTORISTAS ||--o{ VIAGENS : conduz
    ROTAS ||--o{ VIAGENS : define
    VIAGENS ||--o{ ENTREGAS : transporta
    VIAGENS ||--o{ CUSTOS_OPERACIONAIS : gera
    ENTREGAS ||--o{ OCORRENCIAS : registra
    VEICULOS ||--o{ MANUTENCOES : recebe
```
