#!/usr/bin/env python3
"""Script simple pour convertir un modèle CroissantLLM."""

import logging

import click

from src.croissantllm.converter import CroissantConverter


@click.command()
@click.option(
    '--model-id',
    default="illuin-explo/CroissantLLM_ft_translation_correction",
    help='Identifiant du modèle HuggingFace à convertir',
    show_default=True
)
@click.option(
    '--upload',
    is_flag=True,
    help='Uploader automatiquement vers HuggingFace Hub après conversion'
)
@click.option(
    '--repo-id',
    default="Stef500/CroissantLLM_ft_translation_GGUF",
    help='Repository HuggingFace de destination pour l\'upload',
    show_default=True
)
@click.option(
    '--verbose',
    is_flag=True,
    help='Afficher les logs détaillés'
)
def main(model_id: str, upload: bool, repo_id: str, verbose: bool):
    """Convertir un modèle HuggingFace vers GGUF et optionnellement l'uploader."""
    # Configuration du logging
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Message de bienvenue
    click.echo(click.style("🚀 CroissantLLM Converter", fg="cyan", bold=True))
    click.echo(f"📦 Modèle source: {model_id}")
    if upload:
        click.echo(f"☁️  Upload vers: {repo_id}")
    
    # Exécution de la conversion
    converter = CroissantConverter(model_id=model_id)
    
    try:
        output_file = converter.run()
        click.echo(click.style(f"\n✨ Conversion terminée! Fichier GGUF : {output_file}", fg="green"))
        
        # Upload si demandé
        if upload:
            click.echo("\n" + click.style("📤 Début de l'upload vers HuggingFace Hub...", fg="cyan"))
            
            # Demander confirmation
            if not click.confirm(f"Voulez-vous vraiment uploader vers {repo_id} ?"):
                click.echo("Upload annulé.")
                return
                
            model_url = converter.upload_to_hf(
                gguf_file=output_file,
                repo_id=repo_id
            )
            click.echo(click.style(f"\n🎉 Upload réussi!", fg="green", bold=True))
            click.echo(f"🌐 URL: {model_url}")
            
    except Exception as e:
        click.echo(click.style(f"\n❌ Erreur: {e}", fg="red"), err=True)
        raise click.ClickException(str(e))


if __name__ == "__main__":
    main()