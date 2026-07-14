# SatInterpNet — First-Quarter Architecture & Workflow Diagrams

## 1. First-Quarter Workflow

```mermaid
flowchart TD
    A[Research Configuration] --> B[Google Earth Engine]
    B --> C[GOES-16 MCMIPF]
    C --> D[Select CMI C13]
    D --> E[Filter Date and Region]
    E --> F[Inspect Timestamps]
    F --> G[Export GeoTIFF]
    G --> H[Validate Raw Files]
    H --> I[Preprocess to 256x256]
    I --> J[Save Float32 NPY]
    J --> K[Create Temporal Triples]
    K --> L[Chronological Split]
    L --> M[PyTorch Dataset]
    M --> N[PyTorch DataLoader]
    N --> O[Verified Data Pipeline]
```

---

## 2. Training Triple Configuration (`t0 -> t1 -> t2`)

```mermaid
flowchart LR
    A[t0 Real Observation] --> D[Future Model Input]
    B[t1 Real Middle Observation] --> E[Ground Truth Target]
    C[t2 Real Observation] --> D
    D --> F[SatInterpNet]
    F --> G[Predicted t1]
    G --> H[Compare With Real t1]
    E --> H
```

---

## 3. Data State Transitions

```mermaid
stateDiagram-v2
    [*] --> Queried
    Queried --> ExportSubmitted
    ExportSubmitted --> ExportRunning
    ExportRunning --> ExportCompleted
    ExportRunning --> ExportFailed
    ExportCompleted --> RawValidated
    RawValidated --> Processed
    RawValidated --> Quarantined
    Processed --> SequenceCandidate
    SequenceCandidate --> SequenceAccepted
    SequenceCandidate --> SequenceRejected
    SequenceAccepted --> Train
    SequenceAccepted --> Validation
    SequenceAccepted --> Test
```

---

## 4. Data Leakage Prevention

```mermaid
flowchart TD
    A[All Chronological Observations] --> B[Create Valid Triples]
    B --> C{Split by Date}
    C --> D[Train Date Range]
    C --> E[Validation Date Range]
    C --> F[Test Date Range]
    D --> G[Check Shared Source Frames]
    E --> G
    F --> G
    G --> H{Leakage Found?}
    H -->|Yes| I[Reject Split]
    H -->|No| J[Approve Split]
```

---

## 5. PyTorch Spatiotemporal Data Pipeline

```mermaid
flowchart LR
    A[train.csv] --> B[SatelliteInterpolationDataset]
    C[t0 NPY] --> B
    D[t1 NPY] --> B
    E[t2 NPY] --> B
    B --> F[Synchronized Transform]
    F --> G[Tensor Conversion]
    G --> H[DataLoader]
    H --> I[Batch Bx1x256x256]
```
