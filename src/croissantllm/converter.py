"""Module de conversion de modèles HuggingFace vers GGUF."""

import logging
import sys
from pathlib import Path
from typing import Optional
import importlib.util

from huggingface_hub import snapshot_download, HfApi, create_repo


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CroissantConverter:
    """Convertisseur de modèles HuggingFace vers format GGUF."""
    
    def __init__(self, model_id: str = "illuin-explo/CroissantLLM_ft_translation_correction"):
        """
        Initialise le convertisseur.
        
        Args:
            model_id: Identifiant du modèle HuggingFace à télécharger
        """
        self.model_id = model_id
        self.work_dir = Path.cwd()
        self.model_hf_dir = self.work_dir / "model_hf"
        self.llama_cpp_dir = self.work_dir / "llama.cpp"
        self.output_file = self.work_dir / "model_f16.gguf"
        
    def check_dependencies(self) -> bool:
        """
        Vérifie que les dépendances sont installées.
        
        Returns:
            bool: True si toutes les dépendances sont présentes
        """
        logger.info("🔧 Vérification des dépendances...")
        
        required_packages = ["transformers", "sentencepiece", "huggingface_hub", "numpy"]
        missing = []
        
        for package in required_packages:
            if importlib.util.find_spec(package) is None:
                missing.append(package)
                
        if missing:
            logger.error(f"❌ Packages manquants: {', '.join(missing)}")
            logger.error("Installez avec: uv sync")
            return False
            
        logger.info("✅ Toutes les dépendances sont présentes")
        return True
    
    def download_model(self) -> Path:
        """
        Télécharge le modèle depuis HuggingFace.
        
        Returns:
            Path: Chemin vers le modèle téléchargé
        """
        logger.info(f"📥 Téléchargement du modèle {self.model_id}...")
        
        # Créer le dossier si nécessaire
        self.model_hf_dir.mkdir(parents=True, exist_ok=True)
        
        model_dir = snapshot_download(
            repo_id=self.model_id,
            local_dir=str(self.model_hf_dir),
            local_dir_use_symlinks=False
        )
        
        logger.info(f"✅ Modèle téléchargé dans : {model_dir}")
        return Path(model_dir)
    
    def ensure_llama_cpp(self) -> bool:
        """
        Vérifie que llama.cpp est disponible.
        
        Returns:
            bool: True si llama.cpp est présent avec le script de conversion
        """
        if not self.llama_cpp_dir.exists():
            logger.error(f"❌ Le dossier llama.cpp n'existe pas : {self.llama_cpp_dir}")
            logger.info("Clonez le repository avec: git clone https://github.com/ggml-org/llama.cpp")
            return False
            
        convert_script = self.llama_cpp_dir / "convert_hf_to_gguf.py"
        if not convert_script.exists():
            logger.error(f"❌ Script de conversion non trouvé : {convert_script}")
            return False
            
        logger.info("✅ llama.cpp est disponible")
        return True
    
    def convert_to_gguf(self, model_path: Optional[Path] = None) -> Path:
        """
        Convertit le modèle HuggingFace en format GGUF FP16 avec llama.cpp.
        
        Args:
            model_path: Chemin vers le modèle HF (utilise self.model_hf_dir par défaut)
            
        Returns:
            Path: Chemin vers le fichier GGUF généré
        """
        import subprocess
        
        if model_path is None:
            model_path = self.model_hf_dir
            
        logger.info(f"🔄 Conversion du modèle en GGUF FP16...")
        logger.info(f"Source: {model_path}")
        logger.info(f"Destination: {self.output_file}")
        
        # Vérifier que llama.cpp est disponible
        if not self.ensure_llama_cpp():
            raise FileNotFoundError("llama.cpp n'est pas disponible. Clonez le repository d'abord.")
        
        convert_script = self.llama_cpp_dir / "convert_hf_to_gguf.py"
        
        # Commande de conversion
        cmd = [
            sys.executable,
            str(convert_script),
            str(model_path),
            "--outtype", "f16",
            "--outfile", str(self.output_file)
        ]
        
        logger.info(f"Exécution de la commande : {' '.join(cmd)}")
        
        try:
            # Exécuter la conversion
            result = subprocess.run(
                cmd,
                cwd=str(self.llama_cpp_dir),
                capture_output=True,
                text=True,
                timeout=3600  # 1 heure max
            )
            
            if result.returncode != 0:
                logger.error(f"❌ Conversion échouée (code {result.returncode})")
                logger.error(f"STDOUT: {result.stdout}")
                logger.error(f"STDERR: {result.stderr}")
                raise RuntimeError(f"La conversion a échoué avec le code {result.returncode}")
            
            logger.info(f"✅ Conversion terminée avec succès")
            if result.stdout:
                logger.debug(f"Sortie: {result.stdout}")
                
        except subprocess.TimeoutExpired:
            logger.error("❌ Conversion interrompue : délai d'attente dépassé (1h)")
            raise RuntimeError("La conversion a pris trop de temps")
        except Exception as e:
            logger.error(f"❌ Erreur lors de l'exécution : {e}")
            raise
        
        if not self.output_file.exists():
            raise FileNotFoundError(f"La conversion a échoué, fichier non créé : {self.output_file}")
            
        logger.info(f"📦 Fichier GGUF créé : {self.output_file}")
        return self.output_file
    
    def upload_to_hf(self, 
                     gguf_file: Optional[Path] = None,
                     repo_id: str = "Stef500/CroissantLLM_ft_translation_GGUF",
                     commit_message: Optional[str] = None) -> str:
        """
        Upload le modèle GGUF vers HuggingFace Hub.
        
        Args:
            gguf_file: Chemin vers le fichier GGUF (utilise self.output_file par défaut)
            repo_id: ID du repository HuggingFace de destination
            commit_message: Message de commit personnalisé
            
        Returns:
            str: URL du modèle uploadé
        """
        if gguf_file is None:
            gguf_file = self.output_file
            
        if not gguf_file.exists():
            raise FileNotFoundError(f"Le fichier GGUF n'existe pas : {gguf_file}")
            
        logger.info(f"☁️ Upload du modèle vers HuggingFace Hub...")
        logger.info(f"📦 Fichier: {gguf_file.name}")
        logger.info(f"🎯 Repository: {repo_id}")
        
        try:
            # Initialiser l'API HuggingFace
            api = HfApi()
            
            # Créer le repo s'il n'existe pas
            try:
                api.create_repo(repo_id=repo_id, repo_type="model", exist_ok=True)
                logger.info(f"✅ Repository vérifié : {repo_id}")
            except Exception as e:
                logger.warning(f"Note: {e}")
            
            # Générer le nom du fichier basé sur le modèle source
            model_name = self.model_id.split("/")[-1]
            remote_filename = f"{model_name}_f16.gguf"
            
            # Message de commit par défaut
            if commit_message is None:
                commit_message = f"Upload {remote_filename} converted from {self.model_id}"
            
            # Upload du fichier
            logger.info(f"📤 Upload en cours... (cela peut prendre du temps)")
            url = api.upload_file(
                path_or_fileobj=str(gguf_file),
                path_in_repo=remote_filename,
                repo_id=repo_id,
                repo_type="model",
                commit_message=commit_message
            )
            
            # Créer ou mettre à jour le README
            readme_content = f"""---
tags:
- gguf
- croissant
- translation
- correction
base_model: {self.model_id}
---

# {repo_id.split("/")[-1]}

This model has been converted to GGUF format from [{self.model_id}](https://huggingface.co/{self.model_id}).

## Files

- `{remote_filename}` - FP16 GGUF model

## Usage

You can use this model with llama.cpp or any other GGUF-compatible inference engine.

```bash
# Using llama.cpp
./main -m {remote_filename} -p "Your prompt here"
```

## Conversion Details

- Source model: {self.model_id}
- Format: GGUF FP16
- Converted using: CroissantLLM Converter
"""
            
            try:
                api.upload_file(
                    path_or_fileobj=readme_content.encode("utf-8"),
                    path_in_repo="README.md",
                    repo_id=repo_id,
                    repo_type="model",
                    commit_message="Update README"
                )
            except Exception as e:
                logger.warning(f"Impossible de créer/mettre à jour le README : {e}")
            
            model_url = f"https://huggingface.co/{repo_id}/blob/main/{remote_filename}"
            logger.info("✅ Upload terminé avec succès!")
            logger.info(f"🌐 URL du modèle : {model_url}")
            
            return model_url
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de l'upload : {e}")
            raise
    
    def run(self) -> Path:
        """
        Exécute le pipeline complet de conversion.
        
        Returns:
            Path: Chemin vers le fichier GGUF généré
        """
        logger.info("🚀 Démarrage du pipeline de conversion CroissantLLM")
        logger.info("=" * 50)
        
        try:
            # Étape 1 : Vérification des dépendances
            if not self.check_dependencies():
                raise RuntimeError("Dépendances manquantes. Exécutez 'uv sync' pour les installer.")
            
            # Étape 2 : Téléchargement du modèle
            model_path = self.download_model()
            
            # Étape 3 : Conversion en GGUF
            output_file = self.convert_to_gguf(model_path)
            
            logger.info("=" * 50)
            logger.info("🎉 Pipeline terminé avec succès!")
            logger.info(f"📍 Fichier GGUF disponible : {output_file}")
            
            return output_file
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de l'exécution : {e}")
            raise


def main():
    """Point d'entrée principal."""
    converter = CroissantConverter()
    converter.run()


if __name__ == "__main__":
    main()