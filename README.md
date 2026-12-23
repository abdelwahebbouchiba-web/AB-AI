
# AB-AI

**AB-AI** is an independent, rule-based artificial intelligence project developed by Abdelwahab Bouchiba.

The project provides modular tools for multilingual text analysis, basic reasoning, text generation, and persistent conversation memory.

## Supported Languages

- Arabic (Modern Standard Arabic)
- French (Standard French)
- English (Standard English)

## Features

### Language Engine
- Language detection using linguistic indicators.
- Text normalization.
- Basic language validation.
- Arabic dialect detection.
- Support for Arabic, French, and English.

### Reasoning Engine
- Basic problem analysis.
- Step-by-step problem decomposition.
- Safe mathematical expression evaluation.
- Logical comparisons.
- Basic contradiction detection.
- Structured reasoning results.

### Generation Engine
- Extractive text summarization.
- Template-based text expansion.
- Text normalization and rewriting.
- Question generation.
- Introduction and conclusion generation.
- Text formatting and analysis.

### Memory Engine
- Persistent JSON-based storage.
- Conversation creation and management.
- Message history.
- Conversation search.
- Rename and delete operations.
- Memory statistics.

### Integration Engine
- Modular engine loading.
- Component registration.
- Initialization and shutdown management.
- Integration of the project's core components.

## Project Structure

| File | Description |
|---|---|
| `core.py` | Central engine |
| `language.py` | Language processing |
| `reasoning.py` | Basic reasoning |
| `generation.py` | Text generation |
| `memory.py` | Persistent memory |
| `integration.py` | Component integration |
| `README.md` | Project documentation |

## Requirements

- Python 3.8 or later.
- No external Python dependencies.

## Basic Usage

Run the following code from the project directory:

```python
from core import initialize, respond

if initialize():
    result = respond(
        "Explain the importance of artificial intelligence.",
        language="en"
    )

    print(result)
```

## Generation Modes

The generation engine provides the following modes:

- `summary`
- `expand`
- `rewrite`
- `questions`
- `introduction`
- `conclusion`
- `analyze`

## Memory Storage

AB-AI uses JSON files for local conversation storage.

Memory data is created and managed at runtime. Users should protect their local memory files because they may contain conversation content.

## Technical Approach

AB-AI currently uses rule-based processing, linguistic indicators, predefined templates, and structured Python logic.

It is an independent modular project and is not a trained large language model.

## Current Limitations

- Language detection may be uncertain for short or ambiguous text.
- Arabic dialects are not supported as primary processing languages.
- Rewriting currently focuses on text normalization.
- Summarization is extractive and rule-based.
- Contradiction detection is approximate.
- Generated content is based on predefined rules and templates.

## Developer

**Abdelwahab Bouchiba**

AB-AI — Independent Artificial Intelligence Project.
