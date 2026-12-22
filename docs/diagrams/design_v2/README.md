# Diagrams used in SRS v2.0 and Design Document v2.0

| File | What it shows | Source |
|---|---|---|
| `uc4.png` | Use Case Diagram 4: FR-21, FR-22, FR-23 | `uc4.dot` (Graphviz) |
| `uc5.png` | Use Case Diagram 5: FR-24, FR-25 | `uc5.dot` (Graphviz) |
| `class_domain.png` | Domain / conceptual class model with the new classes | `class_domain.mmd` (Mermaid) |
| `class_layers.png` | Refactored architecture: factory, Blueprint sub-packages, repositories (1A, 1B, 1C) | `class_layers.mmd` |
| `class_patterns.png` | Strategy and Adapter (1D) | `class_patterns.mmd` |
| `seq_*.png` | Sequence diagrams: start-up, create shared expense, change password, send reminder | `seq_*.mmd` |

`*_rotated.png` are the same images turned 90° for portrait pages. Rebuild a diagram with
`mmdc -i file.mmd -o file.png -w 2600 -s 1.5` or `dot -Tpng file.dot -o file.png`.
