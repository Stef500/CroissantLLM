# CroissantLLM Converter

Convertisseur simple pour transformer des modèles HuggingFace en format GGUF.

## Prérequis

- Python 3.12+
- uv (gestionnaire de packages Python)
- git (pour cloner llama.cpp)

## Installation

```bash
# Cloner le repository
git clone [votre-repo]
cd CroissantLLM

# Installer les dépendances avec uv
uv sync

# Cloner llama.cpp (requis pour la conversion)
git clone https://github.com/ggml-org/llama.cpp

# Installer les dépendances de llama.cpp
uv pip install -r llama.cpp/requirements.txt
```

## Utilisation

### Script simple

```bash
# Conversion avec le modèle par défaut
python convert_model.py

# Conversion avec un modèle spécifique
python convert_model.py --model-id "autre/modele"

# Mode verbose pour voir tous les logs
python convert_model.py --verbose

# Conversion + upload automatique vers HuggingFace Hub
python convert_model.py --upload

# Upload vers un repo personnalisé
python convert_model.py --upload --repo-id "username/my-gguf-repo"
```

### Utilisation en Python

```python
from src.croissantllm.converter import CroissantConverter

# Créer un convertisseur
converter = CroissantConverter(model_id="illuin-explo/CroissantLLM_ft_translation_correction")

# Lancer la conversion complète
output_file = converter.run()
print(f"Fichier GGUF créé : {output_file}")

# Optionnel : Upload vers HuggingFace Hub
model_url = converter.upload_to_hf(
    repo_id="Stef500/CroissantLLM_ft_translation_GGUF"
)
print(f"Modèle uploadé : {model_url}")
```

### Upload vers HuggingFace Hub

Le convertisseur peut automatiquement uploader vos modèles GGUF vers HuggingFace Hub :

- **Repository par défaut** : `Stef500/CroissantLLM_ft_translation_GGUF`
- **Authentification** : Assurez-vous d'être connecté avec `huggingface-cli login`
- **README automatique** : Un README est généré avec les informations du modèle

## Étapes de conversion

Le convertisseur effectue automatiquement les étapes suivantes :

1. **Vérification des dépendances** : Vérifie que les packages sont installés (via `uv sync`)
2. **Téléchargement du modèle** : Récupération depuis HuggingFace Hub
3. **Conversion GGUF** : Transformation en format GGUF FP16 via llama.cpp (import Python direct, sans subprocess)

## Structure du projet

```
CroissantLLM/
├── src/
│   └── croissantllm/
│       ├── __init__.py
│       └── converter.py      # Module principal de conversion
├── convert_model.py          # Script d'exécution simple
├── pyproject.toml            # Configuration du projet
├── CLAUDE.md                 # Guide pour Claude Code
└── README.md                 # Cette documentation
```

## Logs

Le convertisseur utilise un système de logging pour suivre l'avancée :
- 🔧 Installation des dépendances
- 📥 Téléchargement du modèle
- 🔄 Conversion en cours
- ✅ Étapes complétées
- ❌ Erreurs éventuelles

## Fichiers générés

- `model_hf/` : Modèle HuggingFace téléchargé
- `llama.cpp/` : Repository llama.cpp cloné
- `model_f16.gguf` : Modèle converti au format GGUF FP16